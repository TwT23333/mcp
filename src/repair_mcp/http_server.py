#!/usr/bin/env python3
"""
Moatless MCP Server - HTTP/SSE implementation with FastAPI
"""

import asyncio
import json
import logging
import sys
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional, List
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sse_starlette.sse import EventSourceResponse

from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.types import (
    ServerCapabilities,
    ToolsCapability,
    Tool,
    TextContent,
    CallToolResult,
)

from repair_mcp.tools.registry import ToolRegistry
from repair_mcp.adapters.workspace import WorkspaceAdapter
from repair_mcp.utils.config import Config

logger = logging.getLogger(__name__)

# Global state
workspace_adapter: Optional[WorkspaceAdapter] = None
tool_registry: Optional[ToolRegistry] = None
mcp_server: Optional[Server] = None
active_sessions: Dict[str, Dict[str, Any]] = {}


async def call_tool_by_name(tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    """Call a tool by name with given arguments"""
    if not tool_registry:
        raise HTTPException(status_code=503, detail="Tool registry not initialized")

    try:
        # Get the tool from registry
        tool = tool_registry.get_tool(tool_name)
        if not tool:
            raise HTTPException(status_code=404, detail=f"Tool '{tool_name}' not found")

        # Call the tool
        result = await tool.call(arguments or {})

        # Format result for MCP response
        content = []
        if hasattr(result, 'message') and result.message:
            content.append({
                "type": "text",
                "text": result.message
            })
        else:
            content.append({
                "type": "text",
                "text": str(result)
            })

        return {"content": content}

    except Exception as e:
        logger.error(f"Error calling tool {tool_name}: {e}")
        return {
            "content": [{
                "type": "text",
                "text": f"Tool execution failed: {str(e)}"
            }],
            "isError": True
        }


# Pydantic models for HTTP API
class MCPRequest(BaseModel):
    """MCP request model"""
    method: str = Field(..., description="MCP method name")
    params: Optional[Dict[str, Any]] = Field(default=None, description="Method parameters")
    id: Optional[str] = Field(default=None, description="Request ID")


class MCPResponse(BaseModel):
    """MCP response model"""
    result: Optional[Any] = Field(default=None, description="Result data")
    error: Optional[Dict[str, Any]] = Field(default=None, description="Error information")
    id: Optional[str] = Field(default=None, description="Request ID")


class ToolCallRequest(BaseModel):
    """Tool call request model"""
    tool_name: str = Field(..., description="Name of the tool to call")
    arguments: Optional[Dict[str, Any]] = Field(default=None, description="Tool arguments")


class SessionInfo(BaseModel):
    """Session information model"""
    session_id: str
    workspace_path: str
    created_at: str
    status: str


async def init_server(workspace_path: str) -> None:
    """Initialize the MCP server with workspace"""
    global workspace_adapter, tool_registry, mcp_server
    
    config = Config()
    workspace_adapter = WorkspaceAdapter(workspace_path, config)
    
    # Vector index is now built on-demand using the build_vector_index tool
    logger.info("Server initialized with on-demand vector index building")
    
    tool_registry = ToolRegistry(workspace_adapter)
    mcp_server = Server("moatless-tools")
    
    # Register MCP handlers
    @mcp_server.list_tools()
    async def handle_list_tools() -> list[Tool]:
        """List available tools"""
        if not tool_registry:
            raise RuntimeError("Server not initialized")
        
        tools = tool_registry.get_tools()
        logger.debug(f"Listed {len(tools)} tools")
        return tools

    @mcp_server.call_tool()
    async def handle_call_tool(name: str, arguments: dict | None = None) -> list[TextContent]:
        """Call a tool"""
        if not tool_registry:
            raise RuntimeError("Server not initialized")
        
        arguments = arguments or {}
        logger.info(f"Executing tool: {name} with args: {arguments}")
        
        try:
            result = await tool_registry.execute_tool(name, arguments)
            
            content = []
            
            if result.message:
                content.append(TextContent(
                    type="text",
                    text=result.message
                ))
            
            # Add any additional properties as text
            if hasattr(result, 'properties') and result.properties:
                for key, value in result.properties.items():
                    if key != 'message':
                        content.append(TextContent(
                            type="text",
                            text=f"{key}: {value}"
                        ))
            
            return content
            
        except Exception as e:
            error_msg = f"Tool execution failed for '{name}': {str(e)}"
            logger.error(error_msg, exc_info=True)
            
            return [TextContent(
                type="text",
                text=error_msg
            )]
    
    logger.info(f"🚀 Initialized Moatless MCP Server with workspace: {workspace_path}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """FastAPI lifespan manager"""
    # Startup
    logger.info("🚀 Starting HTTP/SSE MCP Server...")
    yield
    # Shutdown
    logger.info("🛑 Shutting down HTTP/SSE MCP Server...")


# Create FastAPI app
app = FastAPI(
    title="Moatless MCP Server",
    description="MCP Server with HTTP/SSE transport for advanced code analysis",
    version="0.2.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint with server information"""
    return {
        "name": "Moatless MCP Server",
        "version": "0.2.0",
        "transport": "HTTP/SSE",
        "status": "running",
        "capabilities": {
            "tools": True,
            "streaming": True
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "server_initialized": workspace_adapter is not None,
        "active_sessions": len(active_sessions)
    }


@app.post("/session")
async def create_session(workspace_path: str = ".") -> SessionInfo:
    """Create a new MCP session"""
    session_id = str(uuid.uuid4())
    
    try:
        # Initialize server for this session
        await init_server(workspace_path)
        
        session_info = {
            "session_id": session_id,
            "workspace_path": workspace_path,
            "created_at": asyncio.get_event_loop().time(),
            "status": "active"
        }
        
        active_sessions[session_id] = session_info
        
        logger.info(f"Created new session: {session_id} for workspace: {workspace_path}")
        
        return SessionInfo(**session_info)
        
    except Exception as e:
        logger.error(f"Failed to create session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/sessions")
async def list_sessions() -> List[SessionInfo]:
    """List all active sessions"""
    return [SessionInfo(**session) for session in active_sessions.values()]


@app.delete("/session/{session_id}")
async def delete_session(session_id: str):
    """Delete a session"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    del active_sessions[session_id]
    logger.info(f"Deleted session: {session_id}")
    
    return {"message": "Session deleted successfully"}


@app.get("/tools")
async def list_tools() -> List[Dict[str, Any]]:
    """List available MCP tools"""
    if not mcp_server:
        raise HTTPException(status_code=503, detail="Server not initialized")
    
    try:
        # Get tools from the MCP server
        tools = await mcp_server._handle_list_tools()
        
        # Convert Tool objects to dictionaries
        tools_list = []
        for tool in tools:
            tool_dict = {
                "name": tool.name,
                "description": tool.description,
                "inputSchema": tool.inputSchema
            }
            tools_list.append(tool_dict)
        
        return tools_list
        
    except Exception as e:
        logger.error(f"Failed to list tools: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/tools/{tool_name}")
async def call_tool(tool_name: str, request: ToolCallRequest) -> Dict[str, Any]:
    """Call a specific MCP tool"""
    if not mcp_server:
        raise HTTPException(status_code=503, detail="Server not initialized")
    
    try:
        # Call the tool through MCP server
        result = await mcp_server._handle_call_tool(tool_name, request.arguments)
        
        # Convert TextContent objects to dictionaries
        content_list = []
        for content in result:
            if hasattr(content, 'text'):
                content_list.append({
                    "type": content.type,
                    "text": content.text
                })
            else:
                content_list.append(str(content))
        
        return {
            "tool_name": tool_name,
            "result": content_list,
            "status": "success"
        }
        
    except Exception as e:
        logger.error(f"Failed to call tool {tool_name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/message")
async def handle_mcp_message(request: MCPRequest) -> MCPResponse:
    """Handle MCP protocol messages via HTTP"""
    if not mcp_server:
        raise HTTPException(status_code=503, detail="Server not initialized")
    
    try:
        if request.method == "tools/list":
            tools = await mcp_server._handle_list_tools()
            tools_data = [
                {
                    "name": tool.name,
                    "description": tool.description,
                    "inputSchema": tool.inputSchema
                }
                for tool in tools
            ]
            
            return MCPResponse(
                result={"tools": tools_data},
                id=request.id
            )
        
        elif request.method == "tools/call":
            if not request.params:
                raise ValueError("Missing parameters for tool call")
            
            tool_name = request.params.get("name")
            arguments = request.params.get("arguments", {})
            
            if not tool_name:
                raise ValueError("Missing tool name")
            
            result = await mcp_server._handle_call_tool(tool_name, arguments)
            
            content_list = []
            for content in result:
                if hasattr(content, 'text'):
                    content_list.append({
                        "type": content.type,
                        "text": content.text
                    })
                else:
                    content_list.append(str(content))
            
            return MCPResponse(
                result={"content": content_list},
                id=request.id
            )
        
        else:
            raise ValueError(f"Unsupported method: {request.method}")
    
    except Exception as e:
        logger.error(f"MCP message handling failed: {e}")
        return MCPResponse(
            error={
                "code": -32603,
                "message": str(e)
            },
            id=request.id
        )


@app.get("/sse")
async def mcp_sse_endpoint(request: Request):
    """MCP SSE endpoint - handles bidirectional communication over SSE"""
    if not mcp_server:
        raise HTTPException(status_code=503, detail="Server not initialized")

    # This should be a pure SSE endpoint that handles MCP protocol messages
    # The MCP SDK will handle the protocol communication through this stream

    async def event_generator():
        """Generate SSE events for MCP protocol communication"""
        client_id = str(uuid.uuid4())
        logger.info(f"New MCP SSE connection from client: {client_id}")

        try:
            # Create a simple message queue for this client
            message_queue = asyncio.Queue()

            # In a real implementation, you would:
            # 1. Handle incoming messages from the client
            # 2. Process MCP requests (initialize, tools/list, tools/call, etc.)
            # 3. Send responses back through the SSE stream

            # For now, just keep the connection alive
            # The MCP SDK client will send messages through a separate mechanism
            while True:
                # Check if client is still connected
                if await request.is_disconnected():
                    logger.info(f"MCP client {client_id} disconnected")
                    break

                try:
                    # Wait for messages with timeout
                    message = await asyncio.wait_for(message_queue.get(), timeout=30.0)
                    yield {
                        "data": json.dumps(message)
                    }
                except asyncio.TimeoutError:
                    # Send heartbeat to keep connection alive
                    yield {
                        "event": "ping",
                        "data": ""
                    }

        except asyncio.CancelledError:
            logger.info(f"MCP SSE connection cancelled for client: {client_id}")
        except Exception as e:
            logger.error(f"MCP SSE error for client {client_id}: {e}")

    return EventSourceResponse(event_generator())

    elif request.method == "POST":
        # Handle POST request - process JSON-RPC messages
        accept_header = request.headers.get("accept", "")
        content_type = request.headers.get("content-type", "")
        session_id = request.headers.get("mcp-session-id")

        logger.info(f"Received POST request to /mcp")
        logger.info(f"Accept header: {accept_header}")
        logger.info(f"Content-Type header: {content_type}")
        logger.info(f"Session ID: {session_id}")

        if "application/json" not in content_type:
            raise HTTPException(status_code=400, detail="application/json content-type required")

        try:
            # Parse JSON-RPC message
            body = await request.body()
            message = json.loads(body.decode('utf-8'))
            logger.info(f"Received MCP message: {message}")

            # Handle different JSON-RPC message types
            if "method" in message:
                # This is a JSON-RPC request
                if message["method"] == "initialize":
                    # Handle initialization
                    session_id = str(uuid.uuid4())
                    logger.info(f"Creating new MCP session: {session_id}")

                    result = {
                        "protocolVersion": "2025-06-18",
                        "capabilities": {
                            "tools": {},
                            "logging": {}
                        },
                        "serverInfo": {
                            "name": "moatless-tools",
                            "version": "1.0.0"
                        }
                    }

                    response = {
                        "jsonrpc": "2.0",
                        "id": message.get("id"),
                        "result": result
                    }

                    # Return response with session ID header
                    return JSONResponse(
                        content=response,
                        headers={"Mcp-Session-Id": session_id}
                    )

                elif message["method"] == "initialized":
                    # Handle initialized notification
                    logger.info("Received initialized notification")
                    return Response(status_code=202)

                elif message["method"] == "tools/list":
                    # List available tools
                    if not session_id:
                        raise HTTPException(status_code=400, detail="Session ID required for tools/list")

                    tools = await mcp_server._handle_list_tools()
                    tools_data = [
                        {
                            "name": tool.name,
                            "description": tool.description,
                            "inputSchema": tool.inputSchema
                        }
                        for tool in tools
                    ]

                    response = {
                        "jsonrpc": "2.0",
                        "id": message.get("id"),
                        "result": {"tools": tools_data}
                    }

                    return JSONResponse(content=response)

                elif message["method"] == "tools/call":
                    # Call a tool
                    tool_name = message["params"]["name"]
                    arguments = message["params"].get("arguments", {})

                    # Find and call the tool
                    result = await call_tool_by_name(tool_name, arguments)

                    response = {
                        "jsonrpc": "2.0",
                        "id": message.get("id"),
                        "result": result
                    }

                    return JSONResponse(content=response)

                else:
                    # Unknown method
                    error_response = {
                        "jsonrpc": "2.0",
                        "id": message.get("id"),
                        "error": {
                            "code": -32601,
                            "message": f"Method not found: {message['method']}"
                        }
                    }
                    return JSONResponse(content=error_response, status_code=400)

            elif "id" in message and "result" in message:
                # This is a JSON-RPC response - accept it
                return Response(status_code=202)

            elif "method" in message and "id" not in message:
                # This is a JSON-RPC notification - accept it
                return Response(status_code=202)

            else:
                raise HTTPException(status_code=400, detail="Invalid JSON-RPC message")

        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid JSON")
        except Exception as e:
            logger.error(f"Error processing MCP message: {e}")
            error_response = {
                "jsonrpc": "2.0",
                "id": message.get("id") if 'message' in locals() else None,
                "error": {
                    "code": -32603,
                    "message": f"Internal error: {str(e)}"
                }
            }
            return JSONResponse(content=error_response, status_code=500)


@app.get("/events")
async def stream_events(request: Request):
    """Server-Sent Events endpoint for real-time updates"""
    
    async def event_generator():
        """Generate SSE events"""
        client_id = str(uuid.uuid4())
        logger.info(f"New SSE client connected: {client_id}")
        
        try:
            # Send initial connection event
            yield {
                "event": "connected",
                "data": json.dumps({
                    "client_id": client_id,
                    "server": "moatless-mcp",
                    "version": "0.2.0"
                })
            }
            
            # Keep connection alive and send periodic heartbeats
            while True:
                if await request.is_disconnected():
                    logger.info(f"SSE client disconnected: {client_id}")
                    break
                
                # Send heartbeat every 30 seconds
                yield {
                    "event": "heartbeat",
                    "data": json.dumps({
                        "timestamp": asyncio.get_event_loop().time(),
                        "active_sessions": len(active_sessions)
                    })
                }
                
                await asyncio.sleep(30)
                
        except asyncio.CancelledError:
            logger.info(f"SSE connection cancelled for client: {client_id}")
        except Exception as e:
            logger.error(f"SSE error for client {client_id}: {e}")
    
    return EventSourceResponse(event_generator())


async def start_server(
    host: str = "0.0.0.0",
    port: int = 8000,
    workspace_path: str = ".",
    debug: bool = False
):
    """Start the HTTP/SSE MCP server"""
    
    # Set up logging
    log_level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Validate workspace path
    workspace_path_obj = Path(workspace_path).resolve()
    if not workspace_path_obj.exists():
        logger.error(f"Workspace path does not exist: {workspace_path_obj}")
        sys.exit(1)
    
    logger.info(f"🔧 Starting HTTP/SSE MCP Server")
    logger.info(f"📁 Workspace: {workspace_path_obj}")
    logger.info(f"🌐 Server will be available at: http://{host}:{port}")
    
    # Initialize server
    try:
        await init_server(str(workspace_path_obj))
        logger.info("💡 Use 'build_vector_index' tool to create semantic search index when needed")
    except Exception as e:
        logger.error(f"❌ Failed to initialize server: {e}")
        sys.exit(1)
    
    # Start the HTTP server
    config = uvicorn.Config(
        app,
        host=host,
        port=port,
        log_level="info" if not debug else "debug",
        access_log=debug
    )
    
    server = uvicorn.Server(config)
    await server.serve()


async def main():
    """Main entry point for the HTTP/SSE MCP server"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Moatless MCP Server with HTTP/SSE transport",
        epilog="""
Examples:
  %(prog)s --workspace /path/to/project --port 8000
  %(prog)s --workspace . --host 0.0.0.0 --debug
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "--workspace", 
        type=str, 
        default=".", 
        help="Path to workspace directory (default: current directory)"
    )
    parser.add_argument(
        "--host",
        type=str,
        default="0.0.0.0",
        help="Host to bind the server (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to bind the server (default: 8000)"
    )
    parser.add_argument(
        "--jina-api-key",
        type=str,
        help="Jina AI API key for embeddings (enables vector-based semantic search)"
    )
    parser.add_argument(
        "--openai-api-key",
        type=str,
        help="OpenAI API key for embeddings (deprecated, use --jina-api-key instead)"
    )
    parser.add_argument(
        "--debug", 
        action="store_true", 
        help="Enable debug logging"
    )
    
    args = parser.parse_args()
    
    # Set API key if provided
    import os
    if args.jina_api_key:
        os.environ["JINA_API_KEY"] = args.jina_api_key
        logger.info("🔑 Jina AI API key configured for vector-based semantic search")
    elif args.openai_api_key:
        os.environ["OPENAI_API_KEY"] = args.openai_api_key
        logger.warning("⚠️  Using deprecated OpenAI API key. Consider switching to Jina AI")
        logger.info("🔑 OpenAI API key configured for vector-based semantic search")
    elif not os.getenv("JINA_API_KEY") and not os.getenv("OPENAI_API_KEY"):
        logger.warning("⚠️  No API key provided. Will use keyword-based search fallback.")
        logger.info("   💡 For enhanced semantic search, use: --jina-api-key 'your-key'")
    
    try:
        await start_server(
            host=args.host,
            port=args.port,
            workspace_path=args.workspace,
            debug=args.debug
        )
    except KeyboardInterrupt:
        logger.info("🛑 Server stopped by user")
    except Exception as e:
        logger.error(f"❌ Server error: {e}", exc_info=True)
        sys.exit(1)


def run_http_server():
    """Entry point for command line execution"""
    asyncio.run(main())


if __name__ == "__main__":
    run_http_server()
