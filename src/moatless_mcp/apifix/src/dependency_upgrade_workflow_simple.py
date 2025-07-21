#!/usr/bin/env python3
"""
依赖升级工作流程 - 简化版本
实现从本地项目路径到依赖升级的完整流程
"""

import os
import json
import sys
import shutil
import requests
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List, Optional
from urllib.parse import urlparse

from moatless_mcp.apifix.src.sbom.src.sbom_generator import sbom_generator
from moatless_mcp.apifix.src.sbom.myutils.load_config import load_myconfig
from moatless_mcp.apifix.src.crawler.src.check_update import check_update
from moatless_mcp.apifix.src.util.json import load_json_file


class DependencyUpgradeWorkflow:
    def __init__(self):
        self.temp_dir = ""
        self.project_name = ""
        self.project_path = ""
        self.sbom_path = ""
        self.dependencies_dir = ""
        self.base_dir = Path("/home/mcp/src/moatless_mcp/apifix/src")
        
    def set_project_path(self, project_path: str) -> str:
        """
        设置本地项目路径
        """
        print(f"正在设置项目路径: {project_path}")
        
        if not os.path.exists(project_path):
            raise FileNotFoundError(f"项目路径不存在: {project_path}")
            
        # 从路径提取项目名称
        self.project_name = os.path.basename(project_path)
        self.project_path = project_path
        
        print(f"项目路径设置成功: {self.project_path}")
        return self.project_path
        
    def clone_repository(self, github_url: str) -> str:
        """
        克隆GitHub仓库到指定目录
        """
        print(f"正在克隆仓库: {github_url}")
        
        # 从URL提取项目名称
        if github_url.startswith("git@"):
            # 处理SSH格式的URL
            parts = github_url.split(":")
            if len(parts) >= 2:
                path_part = parts[1]
                self.project_name = path_part.split("/")[-1]
            else:
                self.project_name = "unknown_project"
        else:
            # 处理HTTPS格式的URL
            parsed_url = urlparse(github_url)
            path_parts = parsed_url.path.strip('/').split('/')
            if len(path_parts) >= 2:
                self.project_name = path_parts[-1]
            else:
                self.project_name = "unknown_project"
            
        if self.project_name.endswith('.git'):
            self.project_name = self.project_name[:-4]

        # 设置固定的克隆目录
        clone_dir = self.base_dir / "agent" / "test" / "sourceCode"
        self.project_path = os.path.join(clone_dir, self.project_name)

        # 如果目录已存在，则删除
        if os.path.exists(self.project_path):
            print(f"目录 {self.project_path} 已存在，正在删除...")
            shutil.rmtree(self.project_path)

        # 克隆仓库
        try:
            print("正在克隆仓库，这可能需要几分钟时间...")
            # 添加超时和进度显示
            result = subprocess.run(
                ['git', 'clone', github_url, self.project_path], 
                capture_output=True, 
                text=True,
                timeout=300  # 5分钟超时
            )
            
            if result.returncode == 0:
                print(f"仓库克隆成功: {self.project_path}")
                return self.project_path
            else:
                error_msg = result.stderr.strip()
                print(f"克隆失败: {error_msg}")
                
                # 提供更友好的错误信息
                if "Permission denied" in error_msg:
                    print("提示: 如果是私有仓库，请确保已配置SSH密钥或使用HTTPS URL")
                elif "Could not resolve host" in error_msg:
                    print("提示: 请检查网络连接")
                elif "Repository not found" in error_msg:
                    print("提示: 请检查仓库URL是否正确")
                    
                raise subprocess.CalledProcessError(result.returncode, result.args, result.stdout, result.stderr)
                
        except subprocess.TimeoutExpired:
            print("克隆超时，请检查网络连接或尝试使用HTTPS URL")
            raise
        except Exception as e:
            print(f"克隆过程中发生错误: {e}")
            raise
            
    def detect_language(self) -> str:
        """
        检测项目使用的编程语言，并找到项目根目录
        """
        for root, _, files in os.walk(self.project_path):
            if 'pom.xml' in files:
                self.project_path = root
                return 'java'
            elif 'requirements.txt' in files:
                self.project_path = root
                return 'python'
            elif 'go.mod' in files:
                self.project_path = root
                return 'go'
            elif 'conanfile.txt' in files:
                self.project_path = root
                return 'c'
        return 'java'  # 默认返回java
            
    def generate_sbom(self, project_path: str, language: str):
        """
        生成SBOM文件
        """
        print(f"正在生成SBOM文件 (语言: {language})")
        
        current_dir = Path(__file__).parent
        config_path = current_dir / "sbom" / "config.yaml"

        # 更新配置文件，使用绝对路径
        config = load_myconfig(config_path)
        config['global']['project_path'] = project_path
        config['global']['language'] = language
        
        # 保存更新后的配置
        with open('config.yaml', 'w', encoding='utf-8') as f:
            import yaml
            yaml.dump(config, f, default_flow_style=False)
            
        # 生成SBOM
        sbom_gen = sbom_generator()
        sbom_gen.load_config('config.yaml')
        sbom_gen.generate_sbom(project_path)
        
        # 确定SBOM文件路径
        if language == 'java':
            self.sbom_path = os.path.join(project_path, 'target', 'bom.json')
        elif language == 'python':
            self.sbom_path = os.path.join(project_path, 'SBOM.json')
        else:
            self.sbom_path = os.path.join(project_path, 'sbom.json')
            
        print(f"SBOM文件生成完成: {self.sbom_path}")
        
    def check_updates(self) -> List[Dict]:
        """
        检查依赖更新
        """
        print("正在检查依赖更新...")
        
        if not os.path.exists(self.sbom_path):
            raise FileNotFoundError(f"SBOM文件不存在: {self.sbom_path}")
            
        sbom = load_json_file(self.sbom_path)
        data = {'dependencies': sbom['dependencies']}
        results = check_update(data)
        
        print(f"发现 {len(results)} 个依赖项")
        return results
        
    def display_updates(self, updates: List[Dict]):
        """
        显示可更新的依赖
        """
        print("\n" + "="*80)
        print("可更新的依赖项:")
        print("="*80)

        # 排序updates
        updates.sort(key=lambda x: x['artifactId'])
        
        for i, dep in enumerate(updates, 1):
            if dep.get('latestVersion') and dep['currentVersion'] != dep['latestVersion']:
                print(f"{i}. {dep['artifactId']}")
                print(f"   当前版本: {dep['currentVersion']}")
                print(f"   最新版本: {dep['latestVersion']}")
                print(f"   组ID: {dep['groupId']}")
                print()
                
    def get_user_selections(self, updates: List[Dict]) -> List[Dict]:
        """
        获取用户选择的要升级的依赖
        """
        upgradable = [dep for dep in updates if dep.get('latestVersion') and 
                     dep['currentVersion'] != dep['latestVersion']]
        
        if not upgradable:
            print("没有可升级的依赖项")
            return []
            
        self.display_updates(upgradable)
        
        print("请输入要升级的依赖项编号 (用逗号分隔，如: 1,3,5)，或输入 'all' 升级所有:")
        user_input = input().strip()
        
        if user_input.lower() == 'all':
            return upgradable
            
        try:
            indices = [int(x.strip()) - 1 for x in user_input.split(',')]
            selected = [upgradable[i] for i in indices if 0 <= i < len(upgradable)]
            return selected
        except (ValueError, IndexError):
            print("输入格式错误，将升级所有依赖项")
            return upgradable
            
    def setup_dependencies_directory(self):
        """
        设置依赖目录结构
        """
        project_dir = self.base_dir / "agent" / "test" / "dependencies" / self.project_name
        common_dir = project_dir / "common"
        old_dir = project_dir / "old"
        new_dir = project_dir / "new"
        
        # 创建目录
        common_dir.mkdir(parents=True, exist_ok=True)
        old_dir.mkdir(parents=True, exist_ok=True)
        new_dir.mkdir(parents=True, exist_ok=True)
        
        self.dependencies_dir = str(project_dir)
        print(f"依赖目录已创建: {project_dir}")
        
    def download_dependency(self, group_id: str, artifact_id: str, version: str, 
                           target_dir: str) -> Optional[str]:
        """
        下载Maven依赖
        """
        # 构建Maven坐标
        maven_coord = f"{group_id}:{artifact_id}:{version}"
        
        # 使用Maven下载依赖
        try:
            jar_path = os.path.join(target_dir, f"{artifact_id}-{version}.jar")
            cmd = [
                'mvn', 'dependency:get',
                f'-Dartifact={maven_coord}',
                '-Dtransitive=false',
                f'-Ddest={jar_path}'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.project_path)
            
            if result.returncode == 0 and os.path.exists(jar_path):
                return jar_path
                    
        except Exception as e:
            print(f"下载依赖失败 {maven_coord}: {e}")
            exit(10)
            
        return None
        
    def download_dependencies(self, updates: List[Dict], selected: List[Dict]):
        """
        下载所有依赖
        """
        print("正在下载依赖...")

        # 首先清空common, new, old目录
        shutil.rmtree(os.path.join(self.dependencies_dir, "common"))
        shutil.rmtree(os.path.join(self.dependencies_dir, "new"))
        shutil.rmtree(os.path.join(self.dependencies_dir, "old"))
        
        # 下载未升级的依赖到common目录
        common_dir = os.path.join(self.dependencies_dir, "common")
        for dep in updates:
            if dep not in selected:
                jar_path = self.download_dependency(
                    dep['groupId'], dep['artifactId'], dep['currentVersion'], common_dir
                )
                if jar_path:
                    print(f"下载到common: {dep['artifactId']}-{dep['currentVersion']}")
                    
        # 下载升级前的依赖到old目录
        old_dir = os.path.join(self.dependencies_dir, "old")
        for dep in selected:
            jar_path = self.download_dependency(
                dep['groupId'], dep['artifactId'], dep['currentVersion'], old_dir
            )
            if jar_path:
                print(f"下载到old: {dep['artifactId']}-{dep['currentVersion']}")
                
        # 下载升级后的依赖到new目录
        new_dir = os.path.join(self.dependencies_dir, "new")
        for dep in selected:
            jar_path = self.download_dependency(
                dep['groupId'], dep['artifactId'], dep['latestVersion'], new_dir
            )
            if jar_path:
                print(f"下载到new: {dep['artifactId']}-{dep['latestVersion']}")
                
    def find_changelog(self, group_id: str, artifact_id: str, 
                      old_version: str, new_version: str) -> Optional[str]:
        """
        查找更新日志
        """
        print(f"正在查找 {artifact_id} 的更新日志...")
        
        # 尝试多种方式查找更新日志
        sources = [
            # GitHub releases
            f"https://github.com/{group_id.replace('.', '/')}/{artifact_id}/releases",
            # Maven Central
            f"https://search.maven.org/artifact/{group_id}/{artifact_id}",
            # 项目主页
            f"https://{group_id.replace('.', '/')}.github.io/{artifact_id}",
        ]
        
        for source in sources:
            try:
                response = requests.get(source, timeout=10)
                if response.status_code == 200:
                    print(f"找到可能的更新日志源: {source}")
                    return source
            except Exception as e:
                continue
                
        print(f"未找到 {artifact_id} 的更新日志")
        return None
        
    def update_api_doc(self, changelog_found: bool, changelog_content: str = ""):
        """
        更新API文档
        """
        api_doc_path = self.base_dir / "agent" / "api_doc.txt"
        
        if changelog_found and changelog_content:
            # 保存更新日志到api_doc.txt
            with open(api_doc_path, 'w', encoding='utf-8') as f:
                f.write(changelog_content)
            print(f"更新日志已保存到: {api_doc_path}")
        else:
            # 清空api_doc.txt
            with open(api_doc_path, 'w', encoding='utf-8') as f:
                f.write("")
            print("API文档已清空")
            
    def update_user_prompt(self, api_doc_empty: bool):
        """
        更新用户提示
        """
        user_prompt_path = self.base_dir / "agent" / "user_prompt.txt"
        
        if api_doc_empty:
            # 将API_DOC部分设为空
            content = """<filename>
```java
<code>
```

错误信息:
<error>

API更新信息：
No API document.
"""
        else:
            content = """<filename>
```java
<code>
```

错误信息:
<error>

API更新信息：
<api_doc>
"""
            
        with open(user_prompt_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"用户提示已更新: {user_prompt_path}")
        
    def cleanup(self):
        """
        清理函数（当前无操作）
        """
        pass
            
    def run_local(self, project_path: str, auto_select_all: bool = False) -> Dict:
        """
        运行完整的工作流程（本地项目版本）
        返回结果字典，包含状态和详细信息
        """
        result = {
            'success': False,
            'message': '',
            'project_name': '',
            'dependencies_dir': '',
            'selected_count': 0,
            'updates_found': 0,
            'error': None
        }
        
        try:
            # 1. 设置项目路径
            self.set_project_path(project_path)
            
            # 2. 检测语言
            language = self.detect_language()
            print(f"检测到项目语言: {language}")
            
            # 3. 生成SBOM
            self.generate_sbom(self.project_path, language)
            
            # 4. 检查更新
            updates = self.check_updates()
            result['updates_found'] = len(updates)
            
            # 5. 获取用户选择（或自动选择）
            if auto_select_all:
                selected = [dep for dep in updates if dep.get('latestVersion') and 
                           dep['currentVersion'] != dep['latestVersion']]
            else:
                selected = self.get_user_selections(updates)
            
            if not selected:
                result['message'] = "没有可升级的依赖项或没有选择要升级的依赖项"
                result['success'] = True  # 这不算错误，只是没有更新
                return result
                
            result['selected_count'] = len(selected)
                
            # 6. 设置依赖目录
            self.setup_dependencies_directory()
            
            # 7. 下载依赖
            self.download_dependencies(updates, selected)
            
            # 8. 查找更新日志
            changelog_found = False
            changelog_content = ""
            
            for dep in selected:
                changelog = self.find_changelog(
                    dep['groupId'], dep['artifactId'], 
                    dep['currentVersion'], dep['latestVersion']
                )
                if changelog:
                    changelog_found = True
                    changelog_content += f"\n{dep['artifactId']} 更新日志:\n{changelog}\n"
                    
            # 9. 更新API文档
            self.update_api_doc(changelog_found, changelog_content)
            
            # 10. 更新用户提示
            self.update_user_prompt(not changelog_found)
            
            print("\n" + "="*80)
            print("工作流程完成!")
            print(f"项目名称: {self.project_name}")
            print(f"依赖目录: {self.dependencies_dir}")
            print(f"选择的升级项: {len(selected)} 个")
            print("="*80)
            
            result['success'] = True
            result['message'] = "工作流程完成"
            result['project_name'] = self.project_name
            result['dependencies_dir'] = self.dependencies_dir
            
            return result
            
        except Exception as e:
            error_msg = f"工作流程执行失败: {e}"
            print(error_msg)
            result['success'] = False
            result['message'] = error_msg
            result['error'] = str(e)
            return result
        finally:
            self.cleanup()
            
    def run(self, github_url: str) -> int:
        """
        运行完整的工作流程（GitHub版本，保持向后兼容）
        """
        try:
            # 1. 克隆仓库
            self.clone_repository(github_url)
            
            # 2. 检测语言
            language = self.detect_language()
            print(f"检测到项目语言: {language}")
            
            # 3. 生成SBOM
            self.generate_sbom(self.project_path, language)
            
            # 4. 检查更新
            updates = self.check_updates()
            
            # 5. 获取用户选择
            selected = self.get_user_selections(updates)
            
            if not selected:
                print("没有可升级的依赖项或没有选择要升级的依赖项")
                return 10 # 特定的退出码，表示没有更新
                
            # 6. 设置依赖目录
            self.setup_dependencies_directory()
            
            # 7. 下载依赖
            self.download_dependencies(updates, selected)
            
            # 8. 查找更新日志
            changelog_found = False
            changelog_content = ""
            
            for dep in selected:
                changelog = self.find_changelog(
                    dep['groupId'], dep['artifactId'], 
                    dep['currentVersion'], dep['latestVersion']
                )
                if changelog:
                    changelog_found = True
                    changelog_content += f"\n{dep['artifactId']} 更新日志:\n{changelog}\n"
                    
            # 9. 更新API文档
            self.update_api_doc(changelog_found, changelog_content)
            
            # 10. 更新用户提示
            self.update_user_prompt(not changelog_found)
            
            print("\n" + "="*80)
            print("工作流程完成!")
            print(f"项目名称: {self.project_name}")
            print(f"依赖目录: {self.dependencies_dir}")
            print(f"选择的升级项: {len(selected)} 个")
            print("="*80)
            return 0 # 成功
            
        except Exception as e:
            print(f"工作流程执行失败: {e}")
            return 1 # 失败
        finally:
            self.cleanup()


def main():
    """
    主函数
    """
    print("依赖升级工作流程")
    print("="*50)
    
    # 检查命令行参数
    if len(sys.argv) > 1:
        project_path = sys.argv[1]
        print(f"使用命令行参数指定的项目路径: {project_path}")
    else:
        # 获取项目路径
        project_path = input("请输入项目路径: ").strip()
    
    if not project_path:
        print("项目路径不能为空")
        sys.exit(1)
        
    # 创建工作流程实例并运行
    workflow = DependencyUpgradeWorkflow()
    result = workflow.run_local(project_path)
    
    if result['success']:
        print("工作流程执行成功")
        sys.exit(0)
    else:
        print(f"工作流程执行失败: {result['message']}")
        sys.exit(1)


if __name__ == "__main__":
    main() 