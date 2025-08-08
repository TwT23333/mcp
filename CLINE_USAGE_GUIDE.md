# Cline 客户端使用 MCP 服务器指南

## 📋 目录

- [配置 Cline 连接 MCP 服务器](#配置-cline-连接-mcp-服务器)
- [验证连接状态](#验证连接状态)
- [可用工具介绍](#可用工具介绍)
- [实际使用示例](#实际使用示例)
- [常见问题解决](#常见问题解决)
- [高级使用技巧](#高级使用技巧)

## 🔧 配置 Cline 连接 MCP 服务器

### 1. 找到 Cline 配置文件

根据您的操作系统，找到 MCP 配置文件：

**Windows:**
```
%APPDATA%\Code\User\globalStorage\rooveterinaryinc.roo-cline\settings\mcp_settings.json
```

**macOS:**
```
~/Library/Application Support/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings/mcp_settings.json
```

**Linux:**
```
~/.config/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings/mcp_settings.json
```

### 2. 配置 MCP 服务器连接

编辑或创建 `mcp_settings.json` 文件：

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

保存配置文件后，完全重启 VS Code 以加载新的 MCP 配置。

## ✅ 验证连接状态

### 1. 检查 Cline 面板

1. 打开 VS Code
2. 打开 Cline 扩展面板
3. 查看是否显示 MCP 服务器连接状态
4. 应该能看到 "repair-docker" 服务器已连接

### 2. 测试基本连接

在 Cline 聊天框中输入：

```
请帮我查看当前工作区的信息
```

如果连接正常，Cline 会自动调用 `workspace_info` 工具并返回工作区信息。

### 3. 检查可用工具

询问 Cline：

```
你现在可以使用哪些 MCP 工具？
```

Cline 应该会列出所有 16 个可用的工具。

## 🛠️ 可用工具介绍

### 📁 文件操作工具

1. **read_file** - 读取文件内容
   - 支持指定行范围
   - 最大支持 10MB 文件

2. **write_file** - 写入文件内容
   - 自动创建目录
   - 覆盖现有文件

3. **list_files** - 列出目录文件
   - 支持递归列出
   - 可控制深度和隐藏文件

### 🔍 搜索工具

4. **grep** - 文本搜索
   - 支持正则表达式
   - 可指定文件或目录

5. **find_files** - 查找文件
   - 支持通配符模式
   - 可限制结果数量

6. **find_class** - 查找类定义
   - 支持多种编程语言
   - 可指定特定文件

7. **find_function** - 查找函数定义
   - 支持多种编程语言
   - 返回函数位置和签名

### 📝 代码操作工具

8. **string_replace** - 字符串替换
   - 全文替换
   - 支持多行文本

9. **view_code** - 查看代码
   - 语法高亮
   - 行号显示

### 🧠 智能分析工具

10. **semantic_search** - 语义搜索
    - 基于向量嵌入
    - 理解代码语义

11. **build_vector_index** - 构建向量索引
    - 为语义搜索准备数据
    - 一次性操作

12. **vector_index_status** - 索引状态
    - 查看索引是否存在
    - 显示索引统计信息

13. **clear_vector_index** - 清除索引
    - 删除现有索引
    - 释放存储空间

### 🧪 测试工具

14. **run_tests** - 运行测试
    - 支持多种测试框架
    - 可指定测试路径

### 📊 信息工具

15. **workspace_info** - 工作区信息
    - 显示项目结构
    - 统计代码行数

16. **get_repo_understand** - 仓库理解
    - 分析项目结构
    - 生成项目概览

## 💡 实际使用示例

### 示例 1: 代码分析和理解

```
用户: 请帮我分析这个项目的结构，我想了解主要的模块和功能

Cline 会自动：
1. 调用 workspace_info 获取项目信息
2. 调用 list_files 查看目录结构
3. 调用 find_class 和 find_function 分析主要组件
4. 提供项目结构分析报告
```

### 示例 2: 查找和修改代码

```
用户: 找到所有处理用户认证的函数，并帮我添加日志记录

Cline 会自动：
1. 调用 find_function 搜索认证相关函数
2. 调用 read_file 读取相关文件
3. 调用 string_replace 添加日志代码
4. 确认修改结果
```

### 示例 3: 语义搜索和代码重构

```
用户: 我想找到所有处理数据库连接的代码，然后统一重构为连接池模式

Cline 会自动：
1. 调用 build_vector_index（如果索引不存在）
2. 调用 semantic_search 搜索数据库连接相关代码
3. 调用 read_file 查看具体实现
4. 调用 write_file 创建新的连接池代码
5. 调用 string_replace 更新现有代码
```

### 示例 4: 测试和验证

```
用户: 帮我为新添加的功能编写测试，并运行验证

Cline 会自动：
1. 调用 find_function 分析新功能
2. 调用 write_file 创建测试文件
3. 调用 run_tests 执行测试
4. 分析测试结果并提供反馈
```

## 🎯 高级使用技巧

### 1. 组合使用多个工具

```
用户: 请帮我重构这个类，将其拆分为多个小类，并确保所有测试通过

这个请求会触发多个工具的组合使用：
- find_class: 找到目标类
- read_file: 读取类的完整代码
- write_file: 创建新的小类文件
- string_replace: 更新引用
- run_tests: 验证重构结果
```

### 2. 利用语义搜索

```
用户: 找到所有处理错误的代码，我想统一错误处理策略

语义搜索比关键词搜索更智能：
- 能理解"错误处理"的语义
- 找到 try-catch、error handling、exception 等相关代码
- 即使代码中没有直接包含"错误"关键词
```

### 3. 工作区分析

```
用户: 这个项目的代码质量如何？有哪些需要改进的地方？

Cline 会进行全面分析：
- workspace_info: 获取项目概览
- find_function: 分析函数复杂度
- grep: 查找 TODO、FIXME 等标记
- semantic_search: 找到潜在的代码异味
```

## ❗ 常见问题解决

### 问题 1: Cline 显示 MCP 服务器连接失败

**解决方案：**
1. 检查 Docker 容器是否运行：`docker-compose ps`
2. 测试服务器连接：`curl http://localhost:8000/sse`
3. 检查配置文件路径和内容是否正确
4. 重启 VS Code

### 问题 2: 工具调用超时

**解决方案：**
1. 增加超时时间：在配置中设置 `"timeout": 120`
2. 检查服务器日志：`docker-compose logs mcp-server`
3. 确保工作区路径正确挂载

### 问题 3: 语义搜索不工作

**解决方案：**
1. 首先构建向量索引：询问 Cline "请构建向量索引"
2. 检查是否设置了 JINA_API_KEY
3. 确保有足够的磁盘空间存储索引

### 问题 4: 文件操作权限错误

**解决方案：**
1. 检查 Docker 挂载的目录权限
2. 确保容器用户有读写权限
3. 考虑使用用户映射：`user: "${UID}:${GID}"`

## 🚀 最佳实践

### 1. 高效的提问方式

**好的提问：**
```
请帮我分析 src/auth/ 目录下的认证逻辑，找出潜在的安全问题并提供改进建议
```

**避免的提问：**
```
看看代码
```

### 2. 充分利用工具组合

让 Cline 自动选择和组合工具，而不是手动指定单个工具。

### 3. 定期构建向量索引

对于大型项目，定期重新构建向量索引以获得最佳的语义搜索效果。

### 4. 合理设置权限

在 `alwaysAllow` 中只包含您信任的工具，对于写操作要特别谨慎。

---

## 📝 实际对话示例

### 场景 1: 项目初始分析

**用户输入：**
```
我刚接手这个项目，请帮我快速了解项目结构和主要功能
```

**Cline 的响应过程：**
1. 🔍 调用 `workspace_info` 获取项目概览
2. 📁 调用 `list_files` 查看目录结构
3. 🔎 调用 `find_class` 和 `find_function` 分析主要组件
4. 📊 生成项目分析报告

**预期输出：**
```
根据分析，这是一个 Python MCP 服务器项目：

📁 项目结构：
- src/repair_mcp/: 主要源码目录
  - tools/: 工具实现 (16个工具类)
  - adapters/: 适配器层
  - server.py: MCP 服务器实现
- docker/: Docker 部署配置
- tests/: 测试文件

🔧 主要功能模块：
1. 文件操作工具 (读写、列表、搜索)
2. 代码分析工具 (查找类、函数)
3. 语义搜索功能
4. 测试运行工具

💡 建议：
- 先运行 build_vector_index 启用语义搜索
- 查看 tests/ 目录了解使用方式
```

### 场景 2: 代码搜索和分析

**用户输入：**
```
找到所有处理文件操作的代码，我想了解是如何实现的
```

**Cline 的响应过程：**
1. 🧠 调用 `semantic_search` 搜索文件操作相关代码
2. 📖 调用 `read_file` 读取相关文件内容
3. 🔍 调用 `find_class` 查找文件操作类
4. 📝 提供代码分析和说明

### 场景 3: 代码修改和重构

**用户输入：**
```
帮我在所有的工具类中添加更详细的日志记录
```

**Cline 的响应过程：**
1. 🔎 调用 `find_class` 找到所有工具类
2. 📖 调用 `read_file` 读取每个类的代码
3. ✏️ 调用 `string_replace` 添加日志代码
4. ✅ 确认修改结果

### 场景 4: 测试和验证

**用户输入：**
```
为新添加的功能编写测试并运行验证
```

**Cline 的响应过程：**
1. 📝 调用 `write_file` 创建测试文件
2. 🧪 调用 `run_tests` 执行测试
3. 📊 分析测试结果
4. 🔧 根据结果调整代码

## 🎮 交互式命令示例

以下是一些您可以直接在 Cline 中使用的命令示例：

### 基础操作
```
# 查看项目信息
"显示当前工作区的详细信息"

# 列出文件
"列出 src 目录下的所有 Python 文件"

# 读取文件
"读取 src/repair_mcp/server.py 文件的内容"
```

### 搜索操作
```
# 文本搜索
"在项目中搜索所有包含 'async def' 的代码"

# 查找函数
"找到名为 'execute' 的所有函数定义"

# 查找类
"找到所有继承自 MCPTool 的类"
```

### 语义搜索
```
# 构建索引
"请构建向量索引以启用语义搜索"

# 语义搜索
"找到所有处理错误和异常的代码"
"搜索与数据库连接相关的代码"
"找到所有的配置管理代码"
```

### 代码分析
```
# 代码质量分析
"分析这个项目的代码质量，找出需要改进的地方"

# 架构分析
"分析项目的架构设计，说明各个模块的职责"

# 依赖分析
"分析项目的依赖关系，找出潜在的循环依赖"
```

### 重构操作
```
# 代码重构
"重构 FileOperationTool 类，提高代码可读性"

# 添加功能
"为所有工具类添加统一的错误处理机制"

# 优化性能
"优化语义搜索的性能，减少内存使用"
```

## 🔄 工作流程建议

### 1. 项目接手流程
```
1. "显示项目结构和基本信息"
2. "构建向量索引"
3. "分析主要模块和功能"
4. "查看测试覆盖情况"
5. "识别潜在的技术债务"
```

### 2. 功能开发流程
```
1. "分析相关的现有代码"
2. "设计新功能的实现方案"
3. "实现新功能代码"
4. "编写对应的测试"
5. "运行测试验证功能"
```

### 3. 代码审查流程
```
1. "分析代码变更的影响范围"
2. "检查代码风格和规范"
3. "验证测试覆盖率"
4. "查找潜在的安全问题"
5. "提供改进建议"
```

现在您可以充分利用 MCP 服务器的强大功能，通过 Cline 进行高效的代码分析、重构和开发工作了！🎉
