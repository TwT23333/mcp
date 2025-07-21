#!/bin/bash

# 错误提取器运行脚本
# 用法: ./run.sh [--version=old|new] [--projectName=项目名]

# 设置默认值
DEFAULT_VERSION="new"
DEFAULT_PROJECT="greplin-lucene-utils"

# 解析命令行参数
VERSION=$DEFAULT_VERSION
PROJECT_NAME=$DEFAULT_PROJECT

for arg in "$@"
do
    case $arg in
        --version=*)
        VERSION="${arg#*=}"
        shift
        ;;
        --projectName=*)
        PROJECT_NAME="${arg#*=}"
        shift
        ;;
        --help|-h)
        echo "用法: $0 [选项]"
        echo ""
        echo "选项:"
        echo "  --version=old|new     指定依赖版本 (默认: old)"
        echo "  --projectName=项目名   指定项目名称 (默认: greplin-lucene-utils)"
        echo "  --help, -h           显示此帮助信息"
        echo ""
        echo "示例:"
        echo "  $0                                    # 使用默认参数"
        echo "  $0 --version=new                      # 使用新版本依赖"
        echo "  $0 --projectName=my-project           # 检查指定项目"
        echo "  $0 --version=new --projectName=test   # 组合使用"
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
echo "错误提取器 - 开始运行"
echo "=========================================="
echo "项目名称: $PROJECT_NAME"
echo "依赖版本: $VERSION"
echo "=========================================="

# 编译项目（如果需要）
echo "正在编译项目..."
mvn compile -q
if [ $? -ne 0 ]; then
    echo "编译失败！"
    exit 1
fi

# 运行错误检查
echo "正在检查编译错误..."
mvn -e exec:java -q \
    -Dexec.mainClass="com.jdt.ProjectCompiler" \
    -Dexec.args="--version=$VERSION --projectName=$PROJECT_NAME"

echo "=========================================="
echo "错误提取器 - 运行完成"
echo "==========================================" 