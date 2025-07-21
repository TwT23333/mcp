# MCP API Update Tools

本模块提供了用于依赖检查与升级的自动化工具，适用于基于 SBOM 的依赖管理场景。

## 用前须知

- 请前往`mcp/src/moatless_mcp/apifix/src/agent/config.py`，配置自己的MODEL信息：
```python
MODEL_CLIENT_INFO = {
    "model": "", # 模型名称
    "api_key": "", # 模型API密钥  
    "base_url": "", # 模型API地址
}
```

- 请在部署前，在服务器上运行`mcp/src/moatless_mcp/apifix/src/agent/errorExtractor/start-springboot.sh`，确保api_update_tools可以正常工作。

## 工具列表

### 1. DependencyDownloadTool

- **功能**：升级项目依赖。可选择全部升级或指定部分依赖升级。
- **参数**：
  - `project_path` (string, 必填)：项目路径
  - `project_name` (string, 必填)：项目名称
  - `selected_dependencies` (array of int, 可选)：要升级的依赖索引（1-based）
  - `upgrade_all` (bool, 可选)：是否全部升级
- **用法示例**：

  ```python
  result = await tool.execute({
      "project_path": "/path/to/project",
      "project_name": "my-project",
      "selected_dependencies": [1, 3],
      "upgrade_all": False
  })
  ```

### 2. CheckDependenciesTool

- **功能**：检查项目中可升级的依赖，并输出详细信息。
- **参数**：
  - `project_path` (string, 必填)：项目路径
  - `project_name` (string, 必填)：项目名称
- **用法示例**：

  ```python
  result = await tool.execute({
      "project_path": "/path/to/project",
      "project_name": "my-project"
  })
  ```

### 3. DependencyUpgradeTool

- **功能**：通过项目名直接升级依赖（适用于简单场景）。
- **参数**：
  - `project_name` (string, 必填)：项目名称
- **用法示例**：

  ```python
  result = await tool.execute({
      "project_name": "my-project"
  })
  ```

## 测试

测试用例见 `mcp/tests/test_api_update_tools.py`，可参考其中的参数和断言方式。

---

## 工具用法

首先使用CheckDependenciesTool查看可升级依赖，然后使用DependencyDownloadTool选择性升级。
最后使用DependencyUpgradeTool升级所有依赖。

一个可能的用户示例：

```
我希望你帮我检查一下我的项目中哪些依赖可以升级，并帮我升级它们。

我的项目路径是/home/greplin-lucene-utils，项目名是greplin-lucene-utils。

请帮我检查一下哪些依赖可以升级，并帮我升级它们。
```