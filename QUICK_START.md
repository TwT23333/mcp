# MCP 服务器 Docker 快速开始指南

## 🚀 5 分钟快速部署

### 1. 准备工作

确保您的系统已安装：
- Docker
- Docker Compose
- curl（用于测试）

### 2. 克隆或下载项目

```bash
# 如果您有 git 仓库
git clone <your-repo-url>
cd Industrial_Software_MCP

# 或者直接使用现有项目目录
cd /path/to/Industrial_Software_MCP
```

### 3. 一键部署

```bash
# 进入 docker 目录
cd docker

# 运行部署脚本（替换为您的代码路径）
./deploy.sh /path/to/your/code

# 或者不指定路径（需要手动编辑 docker-compose.yml）
./deploy.sh
```

### 4. 验证部署

```bash
# 检查服务状态
docker-compose ps

# 测试 API 端点
curl http://localhost:8000/sse

# 查看日志
docker-compose logs -f mcp-server
```

### 5. 配置 Cline

1. **找到 Cline 配置文件位置**：
   - Windows: `%APPDATA%\Code\User\globalStorage\rooveterinaryinc.roo-cline\settings\mcp_settings.json`
   - macOS: `~/Library/Application Support/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings\mcp_settings.json`
   - Linux: `~/.config/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings\mcp_settings.json`

2. **复制配置内容**：
   ```bash
   # 复制示例配置
   cp docker/cline-mcp-config.json /path/to/cline/mcp_settings.json
   ```

3. **重启 VS Code**

### 6. 测试连接

在 VS Code 中打开 Cline，您应该能看到 MCP 服务器连接成功，并可以使用以下工具：

- `read_file` - 读取文件
- `write_file` - 写入文件
- `list_files` - 列出文件
- `find_function` - 查找函数
- `find_class` - 查找类
- `grep` - 搜索文本
- `workspace_info` - 工作区信息

## 🛠️ 手动配置（如果自动部署失败）

### 1. 编辑 docker-compose.yml

```bash
cd docker
nano docker-compose.yml
```

修改以下行：
```yaml
volumes:
  - /path/to/your/code:/workspace:ro  # 替换为您的实际路径
```

### 2. 手动构建和启动

```bash
# 构建镜像
docker-compose build

# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f mcp-server
```

## 🔧 常见问题解决

### 问题 1: 端口被占用
```bash
# 查看端口占用
lsof -i :8000

# 修改端口（编辑 docker-compose.yml）
ports:
  - "8001:8000"  # 使用 8001 端口
```

### 问题 2: 权限问题
```bash
# 确保代码目录可读
chmod -R 755 /path/to/your/code

# 或者在 docker-compose.yml 中添加用户映射
user: "${UID}:${GID}"
```

### 问题 3: 服务无法启动
```bash
# 查看详细日志
docker-compose logs --tail=50 mcp-server

# 重新构建
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

## 📋 有用的命令

```bash
# 查看服务状态
docker-compose ps

# 查看实时日志
docker-compose logs -f mcp-server

# 重启服务
docker-compose restart mcp-server

# 停止服务
docker-compose down

# 进入容器调试
docker-compose exec mcp-server bash

# 清理所有数据重新开始
docker-compose down -v
docker system prune -f
```

## 🌐 远程访问配置

如果需要从其他机器访问：

1. **修改 docker-compose.yml**：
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

## 🎯 下一步

- 阅读完整文档：`README_Docker_Deployment.md`
- 配置语义搜索：添加 `JINA_API_KEY` 环境变量
- 设置多项目支持：参考高级配置部分
- 配置监控和日志：使用 Prometheus 和 Grafana

## 🆘 获取帮助

如果遇到问题：

1. 检查日志：`docker-compose logs mcp-server`
2. 验证配置：确保路径和端口正确
3. 测试网络：`curl http://localhost:8000/sse`
4. 查看完整文档：`README_Docker_Deployment.md`

---

**恭喜！** 您的 MCP 服务器现在应该正在运行，可以与 Cline 客户端配合使用了！🎉
