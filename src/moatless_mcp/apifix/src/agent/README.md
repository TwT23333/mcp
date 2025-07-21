# APIFix Agent

This repository contains the source code for the APIFix Agent, an automated tool that leverages AI to fix API-related errors in Java code.

## Overview

The APIFix Agent is designed to automate the process of updating code to comply with new API specifications. It takes as input:

*   **API Documentation:** A document describing the changes in an API (e.g., deprecated methods, new classes, etc.).
*   **Error Logs:** Compiler or runtime error logs that indicate issues with API usage.
*   **Source Code:** The Java source code that needs to be repaired.

The agent then analyzes this information, generates repair steps, and applies them to the source code to fix the errors.

## How it Works

The core logic is orchestrated in `main.py` and involves the following steps:

1.  **Task Creation:** The `APIFixTaskBatch` class in `tasks.py` reads the error logs and divides them into individual `APIFixTask`s. Each task encapsulates the information needed for a specific repair, including the file path, error message, and relevant API documentation.
2.  **Repair Generation:** An AI agent (the `apifix_agent`) processes each task to generate a proposed fix.
3.  **Integration:** A "combine team" of agents integrates the generated repair steps into the source code.

## Usage

To run the agent, execute the `main.py` script:

```bash
python main.py
```

The agent will then process the configured API documentation and error logs to repair the source code.

## Configuration

The paths to the API documentation, error logs, and other configuration can be found in `config.py`.

## 注意

如果想要尝试errorExtractor，需要在目录下新建test文件夹，并建立如下结构：
test/sourceCode/, 在sourceCode下clone仓库。
test/errors/{projectName}，运行errorExtractor会在这里自动生成结果
test/dependencies/{projectName}，这里是项目所需的jar包存放地点，注意需要将jar包分类为common, new, old。

