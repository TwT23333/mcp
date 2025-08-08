# MCP 服务器 Docker 部署指南

本文档详细介绍如何将 Moatless MCP 服务器部署到 Docker 容器中，并供外部的 Cline 客户端使用。

## 目录

- [概述](#概述)
- [前置要求](#前置要求)
- [Docker 部署步骤](#docker-部署步骤)
- [配置 Cline 客户端](#配置-cline-客户端)
- [网络配置](#网络配置)
- [故障排除](#故障排除)
- [安全考虑](#安全考虑)

## 概述

MCP (Model Context Protocol) 服务器提供了一套强大的代码分析和操作工具，包括：
- 文件读写操作
- 代码搜索和分析
- 语义搜索（需要向量索引）
- 测试运行
- 工作区信息获取

通过 Docker 部署，可以实现：
- 环境隔离和一致性
- 简化部署流程
- 支持多客户端访问
- 便于扩展和维护

## 前置要求

- Docker 和 Docker Compose
- 需要分析的代码仓库
- Cline 客户端（VS Code 扩展）
- 网络访问权限

## Docker 部署步骤

### 1. 创建 Dockerfile

```dockerfile
FROM python:3.10-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    git \
    curl \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 复制项目文件
COPY . .

# 安装 Python 依赖
RUN pip install --no-cache-dir -r requirements.txt

# 安装 FastMCP
RUN pip install fastmcp

# 创建工作区目录
RUN mkdir -p /workspace

# 暴露端口
EXPOSE 8000

# 设置环境变量
ENV PYTHONPATH=/app/src
ENV MOATLESS_ALLOW_HIDDEN_FILES=true
ENV MOATLESS_ALLOW_VERSION_CONTROL=true
ENV MOATLESS_MAX_FILE_SIZE=20971520

# 启动命令
CMD ["python", "-m", "src.repair_mcp.fastmcp_server", "--workspace", "/workspace", "--host", "0.0.0.0", "--port", "8000", "--debug"]
```

### 2. 创建 docker-compose.yml

```yaml
version: '3.8'

services:
  mcp-server:
    build: .
    ports:
      - "8000:8000"
    volumes:
      # 挂载您的代码仓库到容器的工作区
      - /path/to/your/code:/workspace:ro
      # 可选：挂载配置文件
      - ./config:/app/config:ro
    environment:
      - PYTHONPATH=/app/src
      - MOATLESS_ALLOW_HIDDEN_FILES=true
      - MOATLESS_ALLOW_VERSION_CONTROL=true
      - MOATLESS_MAX_FILE_SIZE=20971520
      # 如果需要语义搜索，添加 API 密钥
      - JINA_API_KEY=your_jina_api_key_here
    restart: unless-stopped
    networks:
      - mcp-network

networks:
  mcp-network:
    driver: bridge
```

### 3. 创建 requirements.txt

```txt
fastapi>=0.104.0
uvicorn>=0.24.0
sse-starlette>=1.6.5
pydantic>=2.5.0
aiofiles>=23.2.1
gitpython>=3.1.40
tree-sitter>=0.20.4
tree-sitter-python>=0.20.4
tree-sitter-javascript>=0.20.3
tree-sitter-typescript>=0.20.5
tree-sitter-java>=0.20.2
tree-sitter-cpp>=0.20.3
tree-sitter-c>=0.20.6
tree-sitter-go>=0.20.0
tree-sitter-rust>=0.20.4
jina>=3.20.0
fastmcp>=2.0.0
```

### 4. 构建和启动容器

```bash
# 构建镜像
docker-compose build

# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f mcp-server

# 检查服务状态
docker-compose ps
```

### 5. 验证部署

```bash
# 测试服务器是否正常运行
curl http://localhost:8000/sse

# 检查工具列表
curl -X POST http://localhost:8000/messages/ \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}'
```

## 配置 Cline 客户端

### 1. 修改 MCP 配置文件

在 VS Code 中，找到 Cline 的 MCP 配置文件，通常位于：
- Windows: `%APPDATA%\Code\User\globalStorage\rooveterinaryinc.roo-cline\settings\mcp_settings.json`
- macOS: `~/Library/Application Support/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings/mcp_settings.json`
- Linux: `~/.config/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings/mcp_settings.json`

### 2. 添加 Docker 服务器配置

```json
{
  "mcpServers": {
    "repair-docker": {
      "autoApprove": [],
      "disabled": false,
      "timeout": 60,
      "url": "http://localhost:8000/sse",
      "alwaysAllow": [
        "build_vector_index",
        "read_file",
        "write_file",
        "list_files",
        "string_replace",
        "grep",
        "find_files",
        "find_class",
        "find_function",
        "view_code",
        "semantic_search",
        "vector_index_status",
        "clear_vector_index",
        "run_tests",
        "workspace_info",
        "get_repo_understand"
      ]
    }
  }
}
```

### 3. 重启 VS Code

重启 VS Code 以加载新的 MCP 配置。

## 网络配置

### 远程访问配置

如果需要从其他机器访问 MCP 服务器：

1. **修改 docker-compose.yml 端口映射**：
```yaml
ports:
  - "0.0.0.0:8000:8000"  # 允许外部访问
```

2. **配置防火墙**：
```bash
# Ubuntu/Debian
sudo ufw allow 8000

# CentOS/RHEL
sudo firewall-cmd --permanent --add-port=8000/tcp
sudo firewall-cmd --reload
```

3. **更新 Cline 配置**：
```json
{
  "url": "http://your-server-ip:8000/sse"
}
```

### 反向代理配置（可选）

使用 Nginx 作为反向代理：

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location /mcp/ {
        proxy_pass http://localhost:8000/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        
        # SSE 特殊配置
        proxy_buffering off;
        proxy_cache off;
    }
}
```

## 故障排除

### 常见问题

1. **连接被拒绝**
   - 检查容器是否正常运行：`docker-compose ps`
   - 检查端口映射：`docker-compose port mcp-server 8000`
   - 查看日志：`docker-compose logs mcp-server`

2. **工具调用失败**
   - 检查工作区挂载：`docker-compose exec mcp-server ls -la /workspace`
   - 验证权限：确保容器有读取工作区的权限

3. **语义搜索不工作**
   - 检查 JINA_API_KEY 环境变量
   - 运行 `build_vector_index` 工具构建索引

### 调试命令

```bash
# 进入容器调试
docker-compose exec mcp-server bash

# 查看详细日志
docker-compose logs --tail=100 -f mcp-server

# 重启服务
docker-compose restart mcp-server

# 重新构建并启动
docker-compose down
docker-compose up --build -d
```

## 安全考虑

### 基本安全措施

1. **限制网络访问**：
   - 仅在必要时暴露端口到外部网络
   - 使用防火墙限制访问源

2. **文件系统权限**：
   - 使用只读挂载：`/path/to/code:/workspace:ro`
   - 避免挂载敏感目录

3. **环境变量安全**：
   - 使用 Docker secrets 管理敏感信息
   - 不在 docker-compose.yml 中硬编码密钥

### 生产环境建议

```yaml
# 生产环境 docker-compose.yml 示例
version: '3.8'

services:
  mcp-server:
    build: .
    ports:
      - "127.0.0.1:8000:8000"  # 仅本地访问
    volumes:
      - /readonly/code:/workspace:ro
    environment:
      - PYTHONPATH=/app/src
    secrets:
      - jina_api_key
    restart: unless-stopped
    user: "1000:1000"  # 非 root 用户
    read_only: true
    tmpfs:
      - /tmp
    cap_drop:
      - ALL
    cap_add:
      - NET_BIND_SERVICE

secrets:
  jina_api_key:
    file: ./secrets/jina_api_key.txt
```

## 总结

通过以上步骤，您可以成功将 MCP 服务器部署到 Docker 容器中，并配置 Cline 客户端进行远程访问。这种部署方式提供了良好的隔离性、可扩展性和维护性。

如有问题，请检查日志文件并参考故障排除部分。

## 高级配置

### 多工作区支持

如果需要支持多个代码仓库，可以创建多个服务实例：

```yaml
version: '3.8'

services:
  mcp-server-project1:
    build: .
    ports:
      - "8001:8000"
    volumes:
      - /path/to/project1:/workspace:ro
    environment:
      - PYTHONPATH=/app/src
    container_name: mcp-project1

  mcp-server-project2:
    build: .
    ports:
      - "8002:8000"
    volumes:
      - /path/to/project2:/workspace:ro
    environment:
      - PYTHONPATH=/app/src
    container_name: mcp-project2
```

对应的 Cline 配置：

```json
{
  "mcpServers": {
    "repair-project1": {
      "disabled": false,
      "url": "http://localhost:8001/sse",
      "alwaysAllow": ["read_file", "write_file", "list_files"]
    },
    "repair-project2": {
      "disabled": false,
      "url": "http://localhost:8002/sse",
      "alwaysAllow": ["read_file", "write_file", "list_files"]
    }
  }
}
```

### 持久化存储

为了保持向量索引和其他数据：

```yaml
services:
  mcp-server:
    build: .
    volumes:
      - /path/to/code:/workspace:ro
      - mcp-data:/app/data  # 持久化数据
    environment:
      - VECTOR_INDEX_PATH=/app/data/vector_index

volumes:
  mcp-data:
    driver: local
```

### 健康检查

添加健康检查确保服务正常运行：

```yaml
services:
  mcp-server:
    build: .
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/sse"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

### 资源限制

限制容器资源使用：

```yaml
services:
  mcp-server:
    build: .
    deploy:
      resources:
        limits:
          cpus: '2.0'
          memory: 4G
        reservations:
          cpus: '0.5'
          memory: 1G
```

## 监控和日志

### 日志配置

```yaml
services:
  mcp-server:
    build: .
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

### 使用 Prometheus 监控

创建 `monitoring/docker-compose.yml`：

```yaml
version: '3.8'

services:
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml

  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
```

## 自动化部署脚本

创建 `deploy.sh` 脚本：

```bash
#!/bin/bash

set -e

echo "🚀 开始部署 MCP 服务器..."

# 检查 Docker 是否运行
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker 未运行，请先启动 Docker"
    exit 1
fi

# 停止现有服务
echo "🛑 停止现有服务..."
docker-compose down

# 构建新镜像
echo "🔨 构建新镜像..."
docker-compose build --no-cache

# 启动服务
echo "▶️ 启动服务..."
docker-compose up -d

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 10

# 健康检查
echo "🔍 检查服务健康状态..."
if curl -f http://localhost:8000/sse > /dev/null 2>&1; then
    echo "✅ MCP 服务器部署成功！"
    echo "🌐 服务地址: http://localhost:8000/sse"
else
    echo "❌ 服务启动失败，请检查日志:"
    docker-compose logs --tail=20 mcp-server
    exit 1
fi

echo "📋 查看服务状态:"
docker-compose ps
```

使用方法：

```bash
chmod +x deploy.sh
./deploy.sh
```

## 备份和恢复

### 备份脚本

```bash
#!/bin/bash

BACKUP_DIR="/backup/mcp-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$BACKUP_DIR"

# 备份配置文件
cp docker-compose.yml "$BACKUP_DIR/"
cp Dockerfile "$BACKUP_DIR/"

# 备份数据卷
docker run --rm -v mcp-data:/data -v "$BACKUP_DIR":/backup alpine \
    tar czf /backup/mcp-data.tar.gz -C /data .

echo "✅ 备份完成: $BACKUP_DIR"
```

### 恢复脚本

```bash
#!/bin/bash

BACKUP_DIR="$1"

if [ -z "$BACKUP_DIR" ]; then
    echo "用法: $0 <备份目录>"
    exit 1
fi

# 停止服务
docker-compose down

# 恢复数据
docker run --rm -v mcp-data:/data -v "$BACKUP_DIR":/backup alpine \
    tar xzf /backup/mcp-data.tar.gz -C /data

# 启动服务
docker-compose up -d

echo "✅ 恢复完成"
```

通过这个完整的部署指南，您可以轻松地将 MCP 服务器部署到 Docker 环境中，并为外部 Cline 客户端提供稳定可靠的服务。
