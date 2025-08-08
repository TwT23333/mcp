# MCP 工具集成指南

本文档详细说明如何将自定义工具集成到 Industrial Software MCP 项目中。本指南将帮助开发者理解项目架构并逐步实现自己的工具。

## 目录
- [项目架构概览](#项目架构概览)
- [工具集成步骤](#工具集成步骤)
- [实现示例](#实现示例)
- [测试与调试](#测试与调试)
- [最佳实践](#最佳实践)
- [常见问题](#常见问题)

## 项目架构概览

### 核心架构组件

```
src/repair_mcp/
├── tools/                 # 工具实现目录
│   ├── base.py           # 基础工具类和结果类
│   ├── registry.py       # 工具注册中心
│   ├── file_operations.py # 文件操作工具
│   ├── search_tools.py   # 搜索工具
│   ├── advanced_tools.py # 高级分析工具
│   ├── vector_tools.py   # 向量数据库工具
│   └── project_understand.py # 项目理解工具
├── adapters/             # 适配器层
│   └── workspace.py      # 工作空间适配器
├── utils/                # 工具类
│   └── config.py         # 配置管理
├── vector/               # 向量索引功能
├── treesitter/           # 代码解析功能
└── server.py             # MCP 服务器主程序
```

### 架构原理

1. **MCPTool 基类**: 所有工具继承自 `MCPTool` 抽象基类
2. **ToolRegistry**: 负责工具的注册和管理
3. **WorkspaceAdapter**: 提供工作空间相关的通用功能
4. **Server**: MCP 协议服务器，处理客户端请求

## 工具集成步骤

### 第一步：创建工具类

在 `src/repair_mcp/tools/` 目录下创建新的工具文件，或在现有文件中添加新工具类。

#### 1.1 继承基类

```python
from repair_mcp.tools.base import MCPTool, ToolResult
from typing import Any, Dict

class YourCustomTool(MCPTool):
    """您的自定义工具描述"""
    
    def __init__(self, workspace):
        super().__init__(workspace)
        # 初始化自定义属性
```

#### 1.2 实现必需的抽象方法

```python
@property
def name(self) -> str:
    """工具名称，必须唯一"""
    return "your_tool_name"

@property
def description(self) -> str:
    """工具功能描述"""
    return "详细描述您的工具功能"

@property
def input_schema(self) -> Dict[str, Any]:
    """工具输入参数的 JSON Schema"""
    return {
        "type": "object",
        "properties": {
            "param1": {
                "type": "string",
                "description": "参数1描述"
            },
            "param2": {
                "type": "integer",
                "description": "参数2描述",
                "minimum": 1
            }
        },
        "required": ["param1"]
    }

async def execute(self, arguments: Dict[str, Any]) -> ToolResult:
    """执行工具逻辑"""
    try:
        # 验证参数
        self.validate_arguments(arguments)
        
        # 提取参数
        param1 = arguments["param1"]
        param2 = arguments.get("param2", 10)
        
        # 执行业务逻辑
        result = await self._your_business_logic(param1, param2)
        
        # 返回结果
        return ToolResult(
            message=f"执行成功: {result}",
            success=True,
            properties={"result": result}
        )
        
    except Exception as e:
        return self.format_error(e)
```

### 第二步：注册工具

在 `src/repair_mcp/tools/registry.py` 中注册您的工具：

#### 2.1 导入工具类

```python
# 在文件顶部添加导入
from repair_mcp.tools.your_tool_file import YourCustomTool
```

#### 2.2 注册到默认工具列表

在 `ToolRegistry._register_default_tools()` 方法中添加：

```python
def _register_default_tools(self):
    """Register all default tools"""
    
    tools = [
        # ... 现有工具 ...
        
        # 您的自定义工具
        YourCustomTool(self.workspace),
    ]
    
    for tool in tools:
        self.register_tool(tool)
```

### 第三步：配置和依赖管理

#### 3.1 添加配置项（如需要）

在 `src/repair_mcp/utils/config.py` 中添加配置：

```python
class Config:
    def __init__(self):
        # ... 现有配置 ...
        
        # 您的工具配置
        self.your_tool_setting = os.getenv("YOUR_TOOL_SETTING", "default_value")
```

#### 3.2 更新依赖项（如需要）

在 `pyproject.toml` 中添加新的依赖：

```toml
[project]
dependencies = [
    # ... 现有依赖 ...
    "your-required-package>=1.0.0",
]
```

## 实现示例

### 示例：简单文本处理工具

```python
"""
示例：文本处理工具
文件位置: src/repair_mcp/tools/text_processing.py
"""

import re
from typing import Any, Dict
from repair_mcp.tools.base import MCPTool, ToolResult

class TextAnalyzerTool(MCPTool):
    """文本分析工具 - 统计文本中的单词、行数等信息"""
    
    @property
    def name(self) -> str:
        return "analyze_text"
    
    @property
    def description(self) -> str:
        return "分析文本内容，统计单词数、行数、字符数等信息"
    
    @property
    def input_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "text": {
                    "type": "string",
                    "description": "要分析的文本内容"
                },
                "detailed": {
                    "type": "boolean",
                    "description": "是否返回详细统计信息",
                    "default": False
                }
            },
            "required": ["text"]
        }
    
    async def execute(self, arguments: Dict[str, Any]) -> ToolResult:
        try:
            self.validate_arguments(arguments)
            
            text = arguments["text"]
            detailed = arguments.get("detailed", False)
            
            # 基础统计
            char_count = len(text)
            line_count = len(text.splitlines())
            word_count = len(text.split())
            
            result = {
                "characters": char_count,
                "lines": line_count,
                "words": word_count
            }
            
            if detailed:
                # 详细统计
                sentences = len(re.findall(r'[.!?]+', text))
                paragraphs = len([p for p in text.split('\n\n') if p.strip()])
                
                result.update({
                    "sentences": sentences,
                    "paragraphs": paragraphs,
                    "avg_words_per_line": round(word_count / max(line_count, 1), 2)
                })
            
            message = f"文本分析完成: {word_count} 个单词, {line_count} 行, {char_count} 个字符"
            
            return ToolResult(
                message=message,
                success=True,
                properties=result
            )
            
        except Exception as e:
            return self.format_error(e)
```

### 示例：复杂工具 - 代码质量检查

```python
"""
示例：代码质量检查工具
文件位置: src/repair_mcp/tools/code_quality.py
"""

import ast
import logging
from pathlib import Path
from typing import Any, Dict, List
from repair_mcp.tools.base import MCPTool, ToolResult

logger = logging.getLogger(__name__)

class CodeQualityTool(MCPTool):
    """代码质量检查工具"""
    
    @property
    def name(self) -> str:
        return "check_code_quality"
    
    @property
    def description(self) -> str:
        return "检查 Python 代码质量，包括复杂度、函数长度、命名规范等"
    
    @property
    def input_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "要检查的 Python 文件路径"
                },
                "max_function_length": {
                    "type": "integer",
                    "description": "函数最大行数限制",
                    "default": 50
                },
                "check_naming": {
                    "type": "boolean",
                    "description": "是否检查命名规范",
                    "default": True
                }
            },
            "required": ["file_path"]
        }
    
    async def execute(self, arguments: Dict[str, Any]) -> ToolResult:
        try:
            self.validate_arguments(arguments)
            
            file_path = arguments["file_path"]
            max_function_length = arguments.get("max_function_length", 50)
            check_naming = arguments.get("check_naming", True)
            
            # 获取绝对路径
            full_path = self.workspace.get_file_path(file_path)
            
            if not full_path.exists():
                return ToolResult(
                    message=f"文件不存在: {file_path}",
                    success=False
                )
            
            # 读取并解析代码
            content = full_path.read_text(encoding='utf-8')
            tree = ast.parse(content)
            
            # 执行检查
            issues = []
            issues.extend(self._check_function_length(tree, max_function_length))
            
            if check_naming:
                issues.extend(self._check_naming_conventions(tree))
            
            # 构建结果
            if issues:
                message = f"发现 {len(issues)} 个代码质量问题"
                result = {
                    "issues_count": len(issues),
                    "issues": issues,
                    "status": "has_issues"
                }
            else:
                message = "代码质量检查通过，未发现问题"
                result = {
                    "issues_count": 0,
                    "issues": [],
                    "status": "passed"
                }
            
            return ToolResult(
                message=message,
                success=True,
                properties=result
            )
            
        except SyntaxError as e:
            return ToolResult(
                message=f"Python 语法错误: {e}",
                success=False
            )
        except Exception as e:
            return self.format_error(e)
    
    def _check_function_length(self, tree: ast.AST, max_length: int) -> List[Dict]:
        """检查函数长度"""
        issues = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                length = node.end_lineno - node.lineno + 1
                if length > max_length:
                    issues.append({
                        "type": "function_too_long",
                        "function": node.name,
                        "line": node.lineno,
                        "length": length,
                        "max_allowed": max_length,
                        "message": f"函数 '{node.name}' 过长 ({length} 行，限制 {max_length} 行)"
                    })
        
        return issues
    
    def _check_naming_conventions(self, tree: ast.AST) -> List[Dict]:
        """检查命名规范"""
        issues = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                if not self._is_snake_case(node.name):
                    issues.append({
                        "type": "naming_convention",
                        "function": node.name,
                        "line": node.lineno,
                        "message": f"函数名 '{node.name}' 不符合 snake_case 规范"
                    })
            elif isinstance(node, ast.ClassDef):
                if not self._is_pascal_case(node.name):
                    issues.append({
                        "type": "naming_convention",
                        "class": node.name,
                        "line": node.lineno,
                        "message": f"类名 '{node.name}' 不符合 PascalCase 规范"
                    })
        
        return issues
    
    def _is_snake_case(self, name: str) -> bool:
        """检查是否为 snake_case"""
        return name.islower() and '_' in name or name.islower()
    
    def _is_pascal_case(self, name: str) -> bool:
        """检查是否为 PascalCase"""
        return name[0].isupper() and not '_' in name
```

### 注册示例工具

在 `registry.py` 中添加：

```python
from repair_mcp.tools.text_processing import TextAnalyzerTool
from repair_mcp.tools.code_quality import CodeQualityTool

# 在 _register_default_tools 方法中添加
tools = [
    # ... 现有工具 ...
    
    # 文本处理工具
    TextAnalyzerTool(self.workspace),
    
    # 代码质量工具
    CodeQualityTool(self.workspace),
]
```

## 测试与调试

### 1. 编写单元测试

在 `tests/` 目录下创建测试文件：

```python
"""
测试文件: tests/test_your_tool.py
"""

import pytest
from unittest.mock import Mock, AsyncMock
from repair_mcp.tools.your_tool_file import YourCustomTool
from repair_mcp.adapters.workspace import WorkspaceAdapter

@pytest.fixture
def mock_workspace():
    """模拟工作空间"""
    workspace = Mock(spec=WorkspaceAdapter)
    workspace.get_file_path.return_value = Mock()
    return workspace

@pytest.fixture
def tool(mock_workspace):
    """创建工具实例"""
    return YourCustomTool(mock_workspace)

@pytest.mark.asyncio
async def test_tool_basic_functionality(tool):
    """测试基本功能"""
    arguments = {
        "param1": "test_value",
        "param2": 20
    }
    
    result = await tool.execute(arguments)
    
    assert result.success is True
    assert "test_value" in result.message

@pytest.mark.asyncio
async def test_tool_error_handling(tool):
    """测试错误处理"""
    arguments = {}  # 缺少必需参数
    
    result = await tool.execute(arguments)
    
    assert result.success is False
    assert "Missing required argument" in result.message
```

### 2. 本地测试

使用以下命令测试工具：

```bash
# 运行特定测试
python -m pytest tests/test_your_tool.py -v

# 运行所有测试
python -m pytest tests/ -v

# 启动服务器进行手动测试
python -m repair_mcp.server --workspace . --debug
```

### 3. 调试技巧

#### 3.1 添加日志

```python
import logging

logger = logging.getLogger(__name__)

async def execute(self, arguments: Dict[str, Any]) -> ToolResult:
    logger.debug(f"执行工具 {self.name}，参数: {arguments}")
    
    try:
        # 业务逻辑
        result = await self._process(arguments)
        logger.info(f"工具 {self.name} 执行成功")
        return result
    except Exception as e:
        logger.error(f"工具 {self.name} 执行失败: {e}", exc_info=True)
        return self.format_error(e)
```

#### 3.2 使用断点调试

```python
# 在需要调试的地方添加断点
import pdb; pdb.set_trace()

# 或使用 IDE 的断点功能
```

## 最佳实践

### 1. 工具设计原则

- **单一职责**: 每个工具专注于一个特定功能
- **幂等性**: 相同输入应产生相同输出
- **错误处理**: 优雅处理各种异常情况
- **性能考虑**: 对于耗时操作，考虑异步处理

### 2. 参数验证

```python
def validate_arguments(self, arguments: Dict[str, Any]) -> None:
    """自定义参数验证"""
    super().validate_arguments(arguments)
    
    # 自定义验证逻辑
    if "file_path" in arguments:
        file_path = arguments["file_path"]
        if not file_path or file_path.startswith("/"):
            raise ValueError("file_path 必须是相对路径")
```

### 3. 资源管理

```python
async def execute(self, arguments: Dict[str, Any]) -> ToolResult:
    try:
        # 打开资源
        resource = await self._acquire_resource()
        
        try:
            # 使用资源
            result = await self._process_with_resource(resource, arguments)
            return result
        finally:
            # 确保资源释放
            await self._release_resource(resource)
            
    except Exception as e:
        return self.format_error(e)
```

### 4. 配置管理

```python
class YourCustomTool(MCPTool):
    def __init__(self, workspace):
        super().__init__(workspace)
        self.config = workspace.config
        
        # 读取工具特定配置
        self.timeout = getattr(self.config, 'your_tool_timeout', 30)
        self.max_retries = getattr(self.config, 'your_tool_max_retries', 3)
```

### 5. 缓存机制

```python
from functools import lru_cache
from typing import Optional

class YourCustomTool(MCPTool):
    def __init__(self, workspace):
        super().__init__(workspace)
        self._cache: Dict[str, Any] = {}
    
    def _get_cached_result(self, key: str) -> Optional[Any]:
        """获取缓存结果"""
        return self._cache.get(key)
    
    def _set_cached_result(self, key: str, value: Any) -> None:
        """设置缓存结果"""
        self._cache[key] = value
    
    async def execute(self, arguments: Dict[str, Any]) -> ToolResult:
        # 构建缓存键
        cache_key = self._build_cache_key(arguments)
        
        # 检查缓存
        cached_result = self._get_cached_result(cache_key)
        if cached_result:
            return cached_result
        
        # 执行业务逻辑
        result = await self._process(arguments)
        
        # 缓存结果
        self._set_cached_result(cache_key, result)
        
        return result
```

## 常见问题

### Q1: 工具注册后不显示

**原因**: 工具可能未正确导入到 registry.py 中

**解决**: 
1. 检查 import 语句
2. 确认工具类已添加到 `tools` 列表中
3. 检查工具名称是否唯一

### Q2: 工具执行时出错

**原因**: 参数验证失败或业务逻辑异常

**解决**:
1. 检查 `input_schema` 定义是否正确
2. 使用 `self.validate_arguments(arguments)` 验证参数
3. 添加详细的错误日志
4. 使用 `self.format_error(e)` 返回错误信息

### Q3: 异步操作不工作

**原因**: 没有正确使用 async/await

**解决**:
1. 确保 `execute` 方法是 `async` 的
2. 在调用异步函数时使用 `await`
3. 使用 `asyncio` 处理并发操作

### Q4: 工作空间路径问题

**原因**: 路径解析错误

**解决**:
1. 使用 `self.workspace.get_file_path(relative_path)` 获取绝对路径
2. 始终验证文件是否存在
3. 使用相对路径作为输入参数

### Q5: 性能问题

**原因**: 同步操作阻塞或资源泄漏

**解决**:
1. 使用异步 I/O 操作
2. 实现适当的缓存机制
3. 及时释放资源
4. 考虑分页或限制结果大小

### Q6: 配置不生效

**原因**: 配置读取顺序或环境变量设置问题

**解决**:
1. 检查环境变量名称
2. 确认配置文件路径
3. 验证配置读取逻辑

## 高级主题

### 1. 集成外部 API

```python
import aiohttp
from typing import Dict, Any

class ExternalAPITool(MCPTool):
    """集成外部 API 的工具示例"""
    
    def __init__(self, workspace):
        super().__init__(workspace)
        self.api_key = workspace.config.external_api_key
        self.base_url = "https://api.example.com"
    
    async def execute(self, arguments: Dict[str, Any]) -> ToolResult:
        async with aiohttp.ClientSession() as session:
            headers = {"Authorization": f"Bearer {self.api_key}"}
            
            async with session.get(
                f"{self.base_url}/endpoint",
                headers=headers,
                params=arguments
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return ToolResult(
                        message="API 调用成功",
                        success=True,
                        properties=data
                    )
                else:
                    return ToolResult(
                        message=f"API 调用失败: {response.status}",
                        success=False
                    )
```

### 2. 流式处理

```python
async def execute(self, arguments: Dict[str, Any]) -> ToolResult:
    """处理大文件的流式工具"""
    file_path = arguments["file_path"]
    full_path = self.workspace.get_file_path(file_path)
    
    processed_lines = 0
    
    try:
        async with aiofiles.open(full_path, mode='r') as file:
            async for line in file:
                # 处理每一行
                await self._process_line(line)
                processed_lines += 1
                
                # 定期报告进度
                if processed_lines % 1000 == 0:
                    logger.info(f"已处理 {processed_lines} 行")
        
        return ToolResult(
            message=f"流式处理完成，共处理 {processed_lines} 行",
            success=True,
            properties={"processed_lines": processed_lines}
        )
        
    except Exception as e:
        return self.format_error(e)
```

通过本指南，您应该能够成功将自定义工具集成到 Industrial Software MCP 项目中。如有疑问，请参考现有工具的实现或查看项目文档。