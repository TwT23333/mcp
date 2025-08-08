#!/bin/bash

# Cline MCP 配置脚本
# 自动检测操作系统并配置 Cline 连接到 MCP 服务器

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

# 检测操作系统
detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        echo "linux"
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        echo "macos"
    elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]]; then
        echo "windows"
    else
        echo "unknown"
    fi
}

# 获取 Cline 配置目录
get_cline_config_dir() {
    local os=$(detect_os)
    
    case $os in
        "linux")
            echo "$HOME/.config/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings"
            ;;
        "macos")
            echo "$HOME/Library/Application Support/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings"
            ;;
        "windows")
            echo "$APPDATA/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings"
            ;;
        *)
            log_error "不支持的操作系统: $OSTYPE"
            exit 1
            ;;
    esac
}

# 创建 MCP 配置
create_mcp_config() {
    local server_url="$1"
    local config_file="$2"
    
    cat > "$config_file" << EOF
{
  "mcpServers": {
    "repair-docker": {
      "autoApprove": [],
      "disabled": false,
      "timeout": 60,
      "url": "$server_url",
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
EOF
}

# 测试 MCP 服务器连接
test_mcp_connection() {
    local server_url="$1"
    
    log_info "测试 MCP 服务器连接: $server_url"
    
    if command -v curl >/dev/null 2>&1; then
        if curl -f -s "$server_url" >/dev/null; then
            log_success "MCP 服务器连接正常"
            return 0
        else
            log_error "无法连接到 MCP 服务器"
            return 1
        fi
    else
        log_warning "curl 未安装，跳过连接测试"
        return 0
    fi
}

# 备份现有配置
backup_existing_config() {
    local config_file="$1"
    
    if [ -f "$config_file" ]; then
        local backup_file="${config_file}.backup.$(date +%Y%m%d_%H%M%S)"
        cp "$config_file" "$backup_file"
        log_success "已备份现有配置到: $backup_file"
    fi
}

# 主函数
main() {
    echo "🔧 Cline MCP 配置脚本"
    echo "====================="
    
    # 获取服务器 URL（默认本地）
    local server_url="${1:-http://localhost:8000/sse}"
    log_info "MCP 服务器 URL: $server_url"
    
    # 检测操作系统
    local os=$(detect_os)
    log_info "检测到操作系统: $os"
    
    # 获取配置目录
    local config_dir=$(get_cline_config_dir)
    local config_file="$config_dir/mcp_settings.json"
    
    log_info "Cline 配置目录: $config_dir"
    log_info "配置文件路径: $config_file"
    
    # 测试服务器连接
    if ! test_mcp_connection "$server_url"; then
        log_warning "服务器连接失败，但仍会创建配置文件"
        log_warning "请确保 MCP 服务器正在运行"
    fi
    
    # 创建配置目录
    if [ ! -d "$config_dir" ]; then
        log_info "创建配置目录..."
        mkdir -p "$config_dir"
    fi
    
    # 备份现有配置
    backup_existing_config "$config_file"
    
    # 创建新配置
    log_info "创建 MCP 配置文件..."
    create_mcp_config "$server_url" "$config_file"
    
    log_success "配置文件已创建: $config_file"
    
    # 显示后续步骤
    echo ""
    log_success "配置完成！"
    echo ""
    echo "📋 后续步骤:"
    echo "1. 重启 VS Code"
    echo "2. 打开 Cline 扩展"
    echo "3. 检查 MCP 服务器连接状态"
    echo "4. 开始使用 MCP 工具！"
    echo ""
    echo "🧪 测试命令:"
    echo "在 Cline 中输入: '显示当前工作区信息'"
    echo ""
    echo "📖 更多信息:"
    echo "查看 CLINE_USAGE_GUIDE.md 了解详细使用方法"
}

# 显示帮助信息
show_help() {
    echo "用法: $0 [MCP_SERVER_URL]"
    echo ""
    echo "参数:"
    echo "  MCP_SERVER_URL    MCP 服务器地址 (默认: http://localhost:8000/sse)"
    echo ""
    echo "示例:"
    echo "  $0                                    # 使用默认本地地址"
    echo "  $0 http://localhost:8000/sse         # 指定本地地址"
    echo "  $0 http://192.168.1.100:8000/sse     # 指定远程地址"
    echo ""
    echo "支持的操作系统:"
    echo "  - Linux"
    echo "  - macOS"
    echo "  - Windows (Git Bash/WSL)"
}

# 脚本入口
if [ "$1" = "--help" ] || [ "$1" = "-h" ]; then
    show_help
    exit 0
fi

main "$1"
