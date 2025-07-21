from moatless_mcp.apifix.src.sbom.myutils.load_config import load_myconfig
from moatless_mcp.apifix.src.sbom.sbom_tools import python_tool, go_tool, java_tool, c_tool

class sbom_generator():
    def __init__(self):
        self.config = None
        self.language = None

    def load_config(self, config_path):
        self.config = load_myconfig(config_path)      
        self.language = self.config['global']['language']  

    def generate_sbom(self, project_path):
        if self.language == 'java':
            java_tool.generate_sbom(project_path, self.config['tools']['java'])
        elif self.language == 'python':
            python_tool.generate_sbom(project_path, self.config['tools']['python'])


    

