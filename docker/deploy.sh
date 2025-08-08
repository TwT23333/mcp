#!/bin/bash

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

log_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

log_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

log_error() {
    echo -e "${RED}❌ $1${NC}"
}

# 检查 Docker 是否运行
check_docker() {
    log_info "检查 Docker 状态..."
    if ! docker info > /dev/null 2>&1; then
        log_error "Docker 未运行，请先启动 Docker"
        exit 1
    fi
    log_success "Docker 运行正常"
}

# 检查配置文件
check_config() {
    log_info "检查配置文件..."
    
    if [ ! -f "docker-compose.yml" ]; then
        log_error "docker-compose.yml 文件不存在"
        exit 1
    fi
    
    if [ ! -f "Dockerfile" ]; then
        log_error "Dockerfile 文件不存在"
        exit 1
    fi
    
    log_success "配置文件检查完成"
}

# 更新工作区路径
update_workspace_path() {
    if [ -n "$1" ]; then
        log_info "更新工作区路径为: $1"
        sed -i "s|/path/to/your/code|$1|g" docker-compose.yml
        log_success "工作区路径已更新"
    else
        log_warning "未指定工作区路径，请手动编辑 docker-compose.yml"
        log_warning "将 '/path/to/your/code' 替换为您的实际代码路径"
    fi
}

# 部署服务
deploy_service() {
    log_info "开始部署 MCP 服务器..."
    
    # 停止现有服务
    log_info "停止现有服务..."
    docker-compose down
    
    # 构建新镜像
    log_info "构建新镜像..."
    docker-compose build --no-cache
    
    # 启动服务
    log_info "启动服务..."
    docker-compose up -d
    
    # 等待服务启动
    log_info "等待服务启动..."
    sleep 15
    
    # 健康检查
    log_info "检查服务健康状态..."
    local max_attempts=10
    local attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        if curl -f http://localhost:8000/sse > /dev/null 2>&1; then
            log_success "MCP 服务器部署成功！"
            log_success "服务地址: http://localhost:8000/sse"
            break
        else
            log_warning "尝试 $attempt/$max_attempts: 服务尚未就绪，等待 5 秒..."
            sleep 5
            ((attempt++))
        fi
    done
    
    if [ $attempt -gt $max_attempts ]; then
        log_error "服务启动失败，请检查日志:"
        docker-compose logs --tail=20 mcp-server
        exit 1
    fi
}

# 显示服务状态
show_status() {
    log_info "服务状态:"
    docker-compose ps
    
    log_info "最近日志:"
    docker-compose logs --tail=10 mcp-server
}

# 主函数
main() {
    echo "🚀 MCP 服务器 Docker 部署脚本"
    echo "================================"
    
    check_docker
    check_config
    update_workspace_path "$1"
    deploy_service
    show_status
    
    echo ""
    log_success "部署完成！"
    echo ""
    echo "📋 有用的命令:"
    echo "  查看日志: docker-compose logs -f mcp-server"
    echo "  重启服务: docker-compose restart mcp-server"
    echo "  停止服务: docker-compose down"
    echo "  进入容器: docker-compose exec mcp-server bash"
    echo ""
    echo "🔗 配置 Cline 客户端:"
    echo "  URL: http://localhost:8000/sse"
    echo "  参考: README_Docker_Deployment.md"
}

# 脚本入口
if [ "$1" = "--help" ] || [ "$1" = "-h" ]; then
    echo "用法: $0 [工作区路径]"
    echo ""
    echo "参数:"
    echo "  工作区路径    要挂载到容器的代码目录路径（可选）"
    echo ""
    echo "示例:"
    echo "  $0 /home/user/my-project"
    echo "  $0"
    exit 0
fi

main "$1"
