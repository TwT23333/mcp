"""
Tests for API update tools
"""

import pytest
from moatless_mcp.tools.api_update_tools import DependencyDownloadTool, CheckDependenciesTool, DependencyUpgradeTool


class TestDependencyDownloadTool:
    @pytest.fixture
    def tool(self):
        return DependencyDownloadTool("/home/mcp")

    @pytest.mark.asyncio
    async def test_dependency_upgrade_with_selection(self, tool):
        """Test dependency upgrade with specific dependency selection"""
        result = await tool.execute({
            "project_path": "/home/greplin-lucene-utils", 
            "project_name": "greplin-lucene-utils",
            "selected_dependencies": [1]  # Select first two dependencies
        })
        
        # 打印result的详细信息
        print(f"\n=== Dependency Upgrade Result (Selection) ===")
        print(f"Success: {result.success}")
        print(f"Message: {result.message}")
        print(f"Properties: {result.properties}")
        print(f"============================================\n")
        
        assert result.success


class TestCheckDependenciesTool:
    @pytest.fixture
    def tool(self):
        return CheckDependenciesTool("/home/mcp")

    @pytest.mark.asyncio
    async def test_check_dependencies(self, tool):
        """Test dependency check"""
        result = await tool.execute({
            "project_path": "/home/greplin-lucene-utils", 
            "project_name": "greplin-lucene-utils"
        })
              
        assert result.success
        assert "upgradable_count" in result.properties
        assert "upgradable_dependencies" in result.properties

class TestDependencyUpgradeTool:
    @pytest.fixture
    def tool(self):
        return DependencyUpgradeTool("/home/mcp")

    @pytest.mark.asyncio
    async def test_dependency_upgrade(self, tool):
        """Test dependency upgrade"""
        result = await tool.execute({
            "project_name": "greplin-lucene-utils"
        })

        assert result.success