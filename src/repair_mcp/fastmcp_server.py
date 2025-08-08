#!/usr/bin/env python3
"""
FastMCP-based HTTP Server for Moatless Tools

This module provides a FastMCP-based HTTP server that exposes Moatless tools
over HTTP using the standard MCP protocol.
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import Any, Dict, Optional

try:
    from fastmcp import FastMCP, Context
except ImportError:
    print("FastMCP not installed. Please install with: pip install fastmcp")
    sys.exit(1)

from repair_mcp.tools.registry import ToolRegistry
from repair_mcp.adapters.workspace import WorkspaceAdapter
from repair_mcp.utils.config import Config

logger = logging.getLogger(__name__)

# Global state
workspace_adapter: Optional[WorkspaceAdapter] = None
tool_registry: Optional[ToolRegistry] = None
mcp_server: Optional[FastMCP] = None


async def init_server(workspace_path: str) -> FastMCP:
    """Initialize the FastMCP server with workspace"""
    global workspace_adapter, tool_registry, mcp_server
    
    config = Config()
    workspace_adapter = WorkspaceAdapter(workspace_path, config)
    
    # Initialize tool registry
    tool_registry = ToolRegistry(workspace_adapter)
    
    # Create FastMCP server
    mcp_server = FastMCP("moatless-tools")
    
    # Register all tools from the registry
    tools = tool_registry.get_tools()
    logger.info(f"Registering {len(tools)} tools with FastMCP server")

    # Define tool wrappers with explicit parameters

    @mcp_server.tool
    async def read_file(file_path: str, start_line: Optional[int] = None, end_line: Optional[int] = None) -> str:
        """Read file contents with optional line range. Supports text files up to 10MB."""
        global tool_registry
        tool = tool_registry.get_tool("read_file")
        args = {"file_path": file_path}
        if start_line is not None:
            args["start_line"] = start_line
        if end_line is not None:
            args["end_line"] = end_line
        result = await tool.execute(args)
        return result.message if hasattr(result, 'message') and result.message else str(result)

    @mcp_server.tool
    async def write_file(file_path: str, content: str, create_dirs: bool = True) -> str:
        """Write content to a file. Creates directories if needed."""
        global tool_registry
        tool = tool_registry.get_tool("write_file")
        result = await tool.execute({"file_path": file_path, "content": content, "create_dirs": create_dirs})
        return result.message if hasattr(result, 'message') and result.message else str(result)

    @mcp_server.tool
    async def list_files(directory_path: str = ".", max_depth: int = 3, include_hidden: bool = False) -> str:
        """List files and directories in the workspace."""
        global tool_registry
        tool = tool_registry.get_tool("list_files")
        result = await tool.execute({"directory_path": directory_path, "max_depth": max_depth, "include_hidden": include_hidden})
        return result.message if hasattr(result, 'message') and result.message else str(result)

    @mcp_server.tool
    async def string_replace(file_path: str, old_str: str, new_str: str) -> str:
        """Replace all occurrences of old_str with new_str in a file."""
        global tool_registry
        tool = tool_registry.get_tool("string_replace")
        result = await tool.execute({"file_path": file_path, "old_str": old_str, "new_str": new_str})
        return result.message if hasattr(result, 'message') and result.message else str(result)

    @mcp_server.tool
    async def grep(pattern: str, file_path: Optional[str] = None, directory: str = ".", max_results: int = 100) -> str:
        """Search for patterns in files using grep."""
        global tool_registry
        tool = tool_registry.get_tool("grep")
        args = {"pattern": pattern, "directory": directory, "max_results": max_results}
        if file_path:
            args["file_path"] = file_path
        result = await tool.execute(args)
        return result.message if hasattr(result, 'message') and result.message else str(result)

    @mcp_server.tool
    async def find_files(pattern: str, directory: str = ".", max_results: int = 100) -> str:
        """Find files matching a pattern."""
        global tool_registry
        tool = tool_registry.get_tool("find_files")
        result = await tool.execute({"pattern": pattern, "directory": directory, "max_results": max_results})
        return result.message if hasattr(result, 'message') and result.message else str(result)

    @mcp_server.tool
    async def workspace_info() -> str:
        """Get information about the workspace."""
        global tool_registry
        tool = tool_registry.get_tool("workspace_info")
        result = await tool.execute({})
        return result.message if hasattr(result, 'message') and result.message else str(result)

    @mcp_server.tool
    async def find_class(class_name: str, file_path: Optional[str] = None) -> str:
        """Find class definitions in the codebase."""
        global tool_registry
        tool = tool_registry.get_tool("find_class")
        args = {"class_name": class_name}
        if file_path:
            args["file_path"] = file_path
        result = await tool.execute(args)
        return result.message if hasattr(result, 'message') and result.message else str(result)

    @mcp_server.tool
    async def find_function(function_name: str, file_path: Optional[str] = None) -> str:
        """Find function definitions in the codebase."""
        global tool_registry
        tool = tool_registry.get_tool("find_function")
        args = {"function_name": function_name}
        if file_path:
            args["file_path"] = file_path
        result = await tool.execute(args)
        return result.message if hasattr(result, 'message') and result.message else str(result)

    @mcp_server.tool
    async def view_code(file_path: str, start_line: Optional[int] = None, end_line: Optional[int] = None) -> str:
        """View code with syntax highlighting and line numbers."""
        global tool_registry
        tool = tool_registry.get_tool("view_code")
        args = {"file_path": file_path}
        if start_line is not None:
            args["start_line"] = start_line
        if end_line is not None:
            args["end_line"] = end_line
        result = await tool.execute(args)
        return result.message if hasattr(result, 'message') and result.message else str(result)

    @mcp_server.tool
    async def semantic_search(query: str, max_results: int = 10) -> str:
        """Search for code semantically using vector embeddings."""
        global tool_registry
        tool = tool_registry.get_tool("semantic_search")
        result = await tool.execute({"query": query, "max_results": max_results})
        return result.message if hasattr(result, 'message') and result.message else str(result)

    @mcp_server.tool
    async def run_tests(test_path: Optional[str] = None, pattern: Optional[str] = None) -> str:
        """Run tests in the workspace."""
        global tool_registry
        tool = tool_registry.get_tool("run_tests")
        args = {}
        if test_path:
            args["test_path"] = test_path
        if pattern:
            args["pattern"] = pattern
        result = await tool.execute(args)
        return result.message if hasattr(result, 'message') and result.message else str(result)

    @mcp_server.tool
    async def build_vector_index() -> str:
        """Build vector index for semantic search."""
        global tool_registry
        tool = tool_registry.get_tool("build_vector_index")
        result = await tool.execute({})
        return result.message if hasattr(result, 'message') and result.message else str(result)

    @mcp_server.tool
    async def vector_index_status() -> str:
        """Get status of the vector index."""
        global tool_registry
        tool = tool_registry.get_tool("vector_index_status")
        result = await tool.execute({})
        return result.message if hasattr(result, 'message') and result.message else str(result)

    @mcp_server.tool
    async def clear_vector_index() -> str:
        """Clear the vector index."""
        global tool_registry
        tool = tool_registry.get_tool("clear_vector_index")
        result = await tool.execute({})
        return result.message if hasattr(result, 'message') and result.message else str(result)

    @mcp_server.tool
    async def get_repo_understand() -> str:
        """Get repository understanding and analysis."""
        global tool_registry
        tool = tool_registry.get_tool("get_repo_understand")
        result = await tool.execute({})
        return result.message if hasattr(result, 'message') and result.message else str(result)

    logger.info(f"🚀 Initialized FastMCP Server with workspace: {workspace_path}")
    logger.info(f"💡 Registered 16 tools")
    
    return mcp_server


def start_server(
    host: str = "0.0.0.0",
    port: int = 8000,
    workspace_path: str = ".",
    debug: bool = False
):
    """Start the FastMCP HTTP server"""

    # Set up logging
    log_level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    logger.info("🚀 Starting FastMCP HTTP Server...")
    logger.info(f"📁 Workspace: {workspace_path}")
    logger.info(f"🌐 Server: http://{host}:{port}")

    # Create server in a separate function that can be called by asyncio.run
    async def create_server():
        return await init_server(workspace_path)

    # Initialize the server
    server = asyncio.run(create_server())

    # Run the server with SSE transport
    server.run(
        transport="sse",
        host=host,
        port=port
    )


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="FastMCP HTTP Server for Moatless Tools")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    parser.add_argument("--workspace", default=".", help="Workspace directory path")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    
    args = parser.parse_args()
    
    try:
        start_server(
            host=args.host,
            port=args.port,
            workspace_path=args.workspace,
            debug=args.debug
        )
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
