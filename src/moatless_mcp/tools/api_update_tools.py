"""
API update tools for MCP
"""

import logging
import sys
import os
from typing import Any, Dict, List

from moatless_mcp.tools.base import MCPTool, ToolResult

from moatless_mcp.apifix.src.dependency_upgrade_workflow_simple import DependencyUpgradeWorkflow
from moatless_mcp.apifix.src.agent.main import main

logger = logging.getLogger(__name__)


class DependencyDownloadTool(MCPTool):
    """Tool to upgrade dependencies in a project"""

    def __init__(self, workspace):
        super().__init__(workspace)

    @property
    def name(self) -> str:
        return "dependency_upgrade"
    
    @property
    def description(self) -> str:
        return "Upgrade dependencies in a project by analyzing SBOM and downloading updated versions"

    @property
    def input_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "project_path": {
                    "type": "string",
                    "description": "Path to the project to upgrade dependencies"
                },
                "selected_dependencies": {
                    "type": "array",
                    "items": {
                        "type": "integer"
                    },
                    "description": "List of dependency indices to upgrade (1-based). If not provided, all upgradable dependencies will be selected."
                },
                "upgrade_all": {
                    "type": "boolean",
                    "description": "If true, upgrade all available dependencies. If false, use selected_dependencies or prompt for selection."
                }
            },
            "required": ["project_path", "project_name"]
        }
    
    async def execute(self, arguments: Dict[str, Any]) -> ToolResult:
        """Execute the dependency upgrade workflow"""
        try:
            project_path = arguments["project_path"]
            selected_dependencies = arguments.get("selected_dependencies", [])
            upgrade_all = arguments.get("upgrade_all", False)
            
            logger.info(f"Starting dependency upgrade for project at {project_path}")
            
            # 创建工作流程实例
            workflow = DependencyUpgradeWorkflow()
            
            # 创建自定义的工作流程类来处理用户选择
            class MCPDependencyUpgradeWorkflow(DependencyUpgradeWorkflow):
                def __init__(self, selected_deps, upgrade_all_flag):
                    super().__init__()
                    self.selected_deps = selected_deps
                    self.upgrade_all_flag = upgrade_all_flag
                
                def get_user_selections(self, updates: List[Dict]) -> List[Dict]:
                    """
                    重写用户选择方法，使用MCP参数而不是stdin输入
                    """
                    upgradable = [dep for dep in updates if dep.get('latestVersion') and 
                                 dep['currentVersion'] != dep['latestVersion']]
                    
                    if not upgradable:
                        print("没有可升级的依赖项")
                        return []
                    
                    self.display_updates(upgradable)
                    
                    if self.upgrade_all_flag:
                        print("自动选择所有可升级的依赖项")
                        return upgradable
                    
                    if self.selected_deps:
                        try:
                            # 将1-based索引转换为0-based索引
                            indices = [i - 1 for i in self.selected_deps if 1 <= i <= len(upgradable)]
                            selected = [upgradable[i] for i in indices if 0 <= i < len(upgradable)]
                            if selected:
                                print(f"选择了 {len(selected)} 个依赖项进行升级")
                                return selected
                            else:
                                print("指定的依赖项索引无效，将升级所有依赖项")
                                return upgradable
                        except (ValueError, IndexError):
                            print("依赖项索引格式错误，将升级所有依赖项")
                            return upgradable
                    else:
                        print("未指定依赖项选择，将升级所有依赖项")
                        return upgradable
            
            # 使用自定义工作流程
            mcp_workflow = MCPDependencyUpgradeWorkflow(selected_dependencies, upgrade_all)
            
            # 运行依赖升级工作流程
            result = mcp_workflow.run_local(project_path)
            
            if result['success']:
                message = f"Dependency upgrade completed successfully. "
                message += f"Project: {result['project_name']}, "
                message += f"Dependencies directory: {result['dependencies_dir']}, "
                message += f"Updates found: {result['updates_found']}, "
                message += f"Selected for upgrade: {result['selected_count']}"
                
                logger.info(f"Dependency upgrade successful: {message}")
                return ToolResult(
                    message=message,
                    properties=result
                )
            else:
                error_msg = f"Dependency upgrade failed: {result['message']}"
                logger.error(error_msg)
                return self.format_error(Exception(error_msg))
                
        except Exception as e:
            error_msg = f"Error during dependency upgrade: {e}"
            logger.error(error_msg)
            return self.format_error(e)

class CheckDependenciesTool(MCPTool):
    """Tool to check available dependency upgrades in a project"""

    def __init__(self, workspace):
        super().__init__(workspace)

    @property
    def name(self) -> str:
        return "check_dependencies"
    
    @property
    def description(self) -> str:
        return "Check available dependency upgrades in a project by analyzing SBOM"

    @property
    def input_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "project_path": {
                    "type": "string",
                    "description": "Path to the project to check dependencies"
                },
                "project_name": {
                    "type": "string",
                    "description": "Name of the project to check dependencies"
                }
            },
            "required": ["project_path", "project_name"]
        }
    
    async def execute(self, arguments: Dict[str, Any]) -> ToolResult:
        """Execute the dependency check workflow"""
        try:
            project_path = arguments["project_path"]
            project_name = arguments["project_name"]
            
            logger.info(f"Starting dependency check for project at {project_path}")
            
            # 创建工作流程实例
            workflow = DependencyUpgradeWorkflow()
            
            # 设置项目路径
            workflow.set_project_path(project_path)
            
            # 检测语言
            language = workflow.detect_language()
            logger.info(f"Detected project language: {language}")
            
            # 生成SBOM
            workflow.generate_sbom(workflow.project_path, language)
            
            # 检查更新
            updates = workflow.check_updates()
            
            # 过滤出可升级的依赖项
            upgradable = [dep for dep in updates if dep.get('latestVersion') and 
                         dep['currentVersion'] != dep['latestVersion']]

            # 排序
            upgradable.sort(key=lambda x: x['artifactId'])
            
            # 格式化输出信息
            if upgradable:
                message = f"Found {len(upgradable)} upgradable dependencies:\n\n"
                for i, dep in enumerate(upgradable, 1):
                    message += f"{i}. {dep['artifactId']}\n"
                    message += f"   Current version: {dep['currentVersion']}\n"
                    message += f"   Latest version: {dep['latestVersion']}\n"
                    message += f"   Group ID: {dep['groupId']}\n\n"
                
                message += f"\nTo upgrade specific dependencies, use the dependency_upgrade tool with selected_dependencies parameter."
                message += f"\nExample: selected_dependencies: [1, 3, 5] to upgrade dependencies 1, 3, and 5"
                message += f"\nOr use upgrade_all: true to upgrade all dependencies."
            else:
                message = "No upgradable dependencies found."

            # 打印以上信息以便调试
            print(message)
            
            logger.info(f"Dependency check completed: {len(upgradable)} upgradable dependencies found")
            return ToolResult(
                message=message,
                properties={
                    "upgradable_count": len(upgradable),
                    "total_dependencies": len(updates),
                    "upgradable_dependencies": upgradable
                }
            )
                
        except Exception as e:
            error_msg = f"Error during dependency check: {e}"
            logger.error(error_msg)
            return self.format_error(e)

class DependencyUpgradeTool(MCPTool):
    """Tool to upgrade dependencies in a project"""

    def __init__(self, workspace):
        super().__init__(workspace)

    @property
    def name(self) -> str:
        return "dependency_upgrade"

    @property
    def description(self) -> str:
        return "Upgrade dependencies in a project by analyzing SBOM and downloading updated versions"

    @property
    def input_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "project_name": {
                    "type": "string",
                    "description": "Name of the project to upgrade dependencies"
                }
            },
            "required": ["project_name"]
        }
    
    async def execute(self, arguments: Dict[str, Any]) -> ToolResult:
        """Execute the dependency upgrade workflow"""   

        try:
            project_name = arguments["project_name"]
            logger.info(f"Starting dependency upgrade for project {project_name}")

            # 调用main
            await main(project_name)

            return ToolResult(
                message="Dependency upgrade completed successfully",
                properties={}
            )
        except Exception as e:
            error_msg = f"Error during dependency upgrade: {e}"
            logger.error(error_msg)
            return self.format_error(e)