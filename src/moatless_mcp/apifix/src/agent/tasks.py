import re
from moatless_mcp.apifix.src.agent.config import USER_PROMPT_PATH

class APIFixTask():
    def __init__(self):
        self.filename = ""
        self.path = ""
        self.error_message = ""
        self.api_doc = ""
        self.user_prompt = ""

    def set_params(self, filename, path, error_message, api_doc):
        self.filename = filename
        self.path = path
        self.error_message = error_message
        self.api_doc = api_doc
    
    def prepare_prompt(self) -> bool:
        try:
            with open(USER_PROMPT_PATH, "r") as f:
                self.user_prompt = f.read()
            with open(f"{self.path}") as f:
                code = f.read()
            self.user_prompt = self.user_prompt.replace("<filename>", self.filename)
            self.user_prompt = self.user_prompt.replace("<code>", code)
            self.user_prompt = self.user_prompt.replace("<error>", self.error_message)
            self.user_prompt = self.user_prompt.replace("<api_doc>", self.api_doc)
            return True
        except Exception as e:
            print(f"Error: {e}")
            return False

class APIFixTaskBatch():
    def __init__(self):
        self.tasks = []
        self.error_logs = []
        self.api_doc = ""

    def set_params(self, api_doc) -> None:
        self.api_doc = api_doc

    def add_error_logs(self, error_log_path) -> None:
        with open(error_log_path, "r") as f:
            error_log = f.read()

        self.error_logs = error_log.split("------")[0:-1]

    def extract_path_and_filename_from_error_log(self, error_log) -> tuple[str, str]:
        path_match = re.search(r"/home.*\.java", error_log, re.MULTILINE)
        path = ""
        filename = ""
        if path_match:
            path = path_match.group(0)
            filename_match = re.search(r'[^/]*\.java', path)
            if filename_match:
                filename = filename_match.group(0)
        else:
            raise ValueError("Error log does not contain path")
        return path, filename

    def divide_tasks(self) -> None:
        for error_log in self.error_logs:
            path, filename = self.extract_path_and_filename_from_error_log(error_log)
            task = APIFixTask()
            task.set_params(filename, path, error_log, self.api_doc)
            self.tasks.append(task)

    def get_tasks(self) -> list[APIFixTask]:
        return self.tasks
