#!/bin/bash

# Spring Boot 启动脚本
# 用法: ./start-springboot.sh [选项]

# 设置默认值
DEFAULT_PORT=8080
DEFAULT_PROFILE="dev"

# 解析命令行参数
PORT=$DEFAULT_PORT
PROFILE=$DEFAULT_PROFILE

for arg in "$@"
do
    case $arg in
        --port=*)
        PORT="${arg#*=}"
        shift
        ;;
        --profile=*)
        PROFILE="${arg#*=}"
        shift
        ;;
        --help|-h)
        echo "用法: $0 [选项]"
        echo ""
        echo "选项:"
        echo "  --port=端口号         指定服务端口 (默认: 8080)"
        echo "  --profile=环境        指定运行环境 (默认: dev)"
        echo "  --help, -h           显示此帮助信息"
        echo ""
        echo "示例:"
        echo "  $0                                    # 使用默认参数"
        echo "  $0 --port=9090                       # 指定端口"
        echo "  $0 --profile=prod                    # 指定环境"
        echo "  $0 --port=9090 --profile=prod        # 组合使用"
        exit 0
        ;;
        *)
        echo "未知参数: $arg"
        echo "使用 --help 查看帮助信息"
        exit 1
        ;;
    esac
done

# 检查是否在正确的目录
if [ ! -f "pom.xml" ]; then
    echo "错误: 请在 errorExtractor 目录下运行此脚本"
    exit 1
fi

echo "=========================================="
echo "Spring Boot 应用启动"
echo "=========================================="
echo "端口: $PORT"
echo "环境: $PROFILE"
echo "=========================================="

# 检查Java版本
echo "检查Java版本..."
java -version
if [ $? -ne 0 ]; then
    echo "错误: 未找到Java环境"
    exit 1
fi

# 清理并编译项目
echo "正在清理和编译项目..."
mvn clean compile -q
if [ $? -ne 0 ]; then
    echo "编译失败！"
    exit 1
fi

# 启动Spring Boot应用
echo "正在启动Spring Boot应用..."
echo "访问地址: http://localhost:$PORT"
echo "按 Ctrl+C 停止应用"
echo "=========================================="

# 使用spring-boot:run启动应用
mvn spring-boot:run \
    -Dspring-boot.run.jvmArguments="-Dserver.port=$PORT -Dspring.profiles.active=$PROFILE" 