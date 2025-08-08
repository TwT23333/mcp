FROM python:3.10-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    git \
    curl \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 复制 requirements 文件
COPY requirements.txt .

# 安装 Python 依赖
RUN pip install --no-cache-dir -r requirements.txt

# 安装 FastMCP
RUN pip install fastmcp

# 复制项目文件
COPY src/ ./src/
COPY *.py ./

# 创建工作区目录
RUN mkdir -p /workspace

# 创建非 root 用户
RUN useradd -m -u 1000 mcpuser && \
    chown -R mcpuser:mcpuser /app /workspace

# 切换到非 root 用户
USER mcpuser

# 暴露端口
EXPOSE 8000

# 设置环境变量
ENV PYTHONPATH=/app/src
ENV MOATLESS_ALLOW_HIDDEN_FILES=true
ENV MOATLESS_ALLOW_VERSION_CONTROL=true
ENV MOATLESS_MAX_FILE_SIZE=20971520

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/sse || exit 1

# 启动命令
CMD ["python", "-m", "src.repair_mcp.fastmcp_server", "--workspace", "/workspace", "--host", "0.0.0.0", "--port", "8000", "--debug"]
