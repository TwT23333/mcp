# HTTP/SSE MCP 服务器部署指南

## HTTP/SSE 传输模式部署

### 前提条件

1. 安装 VS Code
2. 安装 Cline 扩展（支持 HTTP MCP 连接）
3. Python 3.10+ 环境

### 步骤 1: 安装依赖

```bash
# 进入项目目录
cd Industrial_Software_MCP

# 安装包含 HTTP 依赖的服务器
pip install -e .

# 验证 HTTP 服务器安装
Industrial_Software_MCP_HTTP --help
```

### 步骤 2: 启动 HTTP/SSE 服务器

#### 基础启动
```bash
# 使用默认配置启动（监听 0.0.0.0:8000）
Industrial_Software_MCP_HTTP --workspace /path/to/your/project

# 自定义端口和主机
Industrial_Software_MCP_HTTP --workspace . --host 127.0.0.1 --port 8080

# 启用调试模式
Industrial_Software_MCP_HTTP --workspace . --debug
```

#### 带 API 密钥启动（推荐）
```bash
# 使用 Jina AI（推荐）
Industrial_Software_MCP_HTTP --workspace . --jina-api-key "your-jina-key"

# 或使用 OpenAI（已弃用）
Industrial_Software_MCP_HTTP --workspace . --openai-api-key "your-openai-key"
```

### 步骤 3: 配置 Cline 连接 HTTP MCP 服务器

#### 方法 A: 通过 Cline MCP 设置界面

1. 打开 VS Code
2. 打开 Cline 扩展
3. 在 Cline 界面中点击设置按钮 (齿轮图标)
4. 选择 "MCP Servers"
5. 点击 "Add Server" 添加新的 MCP 服务器
6. 选择传输类型为 "HTTP"
7. 填写以下配置：

```
Server Name: moatless-http
Transport Type: http
Base URL: http://localhost:8000
Timeout: 60
```

#### 方法 B: 直接编辑 MCP 设置文件

编辑 `~/.vscode-server/data/User/globalStorage/rooveterinaryinc.roo-cline/settings/mcp_settings.json`：

```json
{
  "mcpServers": {
    "moatless-http": {
      "autoApprove": [],
      "disabled": false,
      "timeout": 60,
      "transportType": "http",
      "baseUrl": "http://localhost:8000",
      "alwaysAllow": []
    }
  }
}
```

#### 方法 C: 项目特定配置

在项目根目录创建 `.vscode/settings.json`：

```json
{
  "cline.mcpServers": {
    "moatless-http": {
      "transportType": "http",
      "baseUrl": "http://localhost:8000",
      "timeout": 60
    }
  }
}
```

### 步骤 4: 验证 HTTP 连接

1. 确保 HTTP 服务器正在运行：
   ```bash
   curl http://localhost:8000/
   ```

2. 检查健康状态：
   ```bash
   curl http://localhost:8000/health
   ```

3. 列出可用工具：
   ```bash
   curl http://localhost:8000/tools
   ```

4. 在 Cline 中测试连接：
   ```
   请使用 workspace_info 工具查看当前项目信息
   ```

### HTTP API 端点

#### 基础端点
- `GET /` - 服务器信息
- `GET /health` - 健康检查
- `GET /tools` - 列出所有可用工具
- `POST /tools/{tool_name}` - 调用特定工具

#### 会话管理
- `POST /session` - 创建新会话
- `GET /sessions` - 列出所有会话
- `DELETE /session/{session_id}` - 删除会话

#### MCP 协议端点
- `POST /message` - 处理 MCP 协议消息
- `GET /events` - SSE 事件流（实时更新）

### 使用示例

#### 1. 直接 API 调用
```bash
# 列出工具
curl -X GET http://localhost:8000/tools

# 调用工具
curl -X POST http://localhost:8000/tools/read_file \
  -H "Content-Type: application/json" \
  -d '{"arguments": {"file_path": "README.md", "start_line": 1, "end_line": 10}}'
```

#### 2. MCP 协议调用
```bash
# 列出工具（MCP 格式）
curl -X POST http://localhost:8000/message \
  -H "Content-Type: application/json" \
  -d '{"method": "tools/list", "id": "1"}'

# 调用工具（MCP 格式）
curl -X POST http://localhost:8000/message \
  -H "Content-Type: application/json" \
  -d '{
    "method": "tools/call",
    "params": {
      "name": "read_file",
      "arguments": {"file_path": "README.md"}
    },
    "id": "2"
  }'
```

#### 3. SSE 事件流
```bash
# 监听实时事件
curl -N -H "Accept: text/event-stream" http://localhost:8000/events
```

### 故障排除

#### 问题：服务器无法启动
```bash
# 检查端口是否被占用
netstat -tlnp | grep :8000

# 使用不同端口
Industrial_Software_MCP_HTTP --workspace . --port 8080
```

#### 问题：Cline 无法连接
1. 确保服务器正在运行
2. 检查防火墙设置
3. 验证 URL 配置正确
4. 查看服务器日志

#### 问题：权限错误
```bash
# 检查工作空间权限
ls -la /path/to/workspace

# 使用相对路径
Industrial_Software_MCP_HTTP --workspace .
```

### 高级配置

#### 多实例运行
```bash
# 实例 1 - 项目 A
Industrial_Software_MCP_HTTP --workspace /project-a --port 8000

# 实例 2 - 项目 B  
Industrial_Software_MCP_HTTP --workspace /project-b --port 8001
```

#### 反向代理配置（Nginx）
```nginx
server {
    listen 80;
    server_name mcp.example.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        
        # SSE 支持
        proxy_buffering off;
        proxy_cache off;
        proxy_set_header Connection '';
        proxy_http_version 1.1;
        chunked_transfer_encoding off;
    }
}
```

### 性能优化

1. **使用适当的并发设置**
2. **配置合理的超时值**
3. **启用 gzip 压缩**（如果使用反向代理）
4. **监控内存使用情况**

### 对比：stdio vs HTTP/SSE

| 特性 | stdio | HTTP/SSE |
|------|-------|----------|
| 连接方式 | 进程间通信 | 网络连接 |
| 多客户端 | ❌ 单客户端 | ✅ 多客户端 |
| 远程访问 | ❌ 本地仅 | ✅ 网络访问 |
| 实时更新 | ❌ 无 | ✅ SSE 支持 |
| 部署复杂度 | 简单 | 中等 |
| 性能 | 高 | 中等 |
| 调试便利性 | 低 | 高 |

HTTP/SSE 模式为您提供了更大的灵活性和更好的可扩展性！
