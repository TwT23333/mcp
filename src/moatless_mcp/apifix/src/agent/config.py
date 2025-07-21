import datetime
import os
import glob
from autogen_core.models import ModelFamily, ModelInfo

MODEL_INFO = ModelInfo(
    family=ModelFamily.R1,
    vision=False,
    json_output=False,
    function_calling=True,
    structured_output=True,
)


MODEL_CLIENT_INFO = {
    "model": "",
    "api_key": "",
    "base_url": "",
}

# BASE_PATH = "/home/dasai_project/src/agent"
BASE_PATH = os.path.dirname(os.path.abspath(__file__))
API_DOC_PATH = os.path.join(BASE_PATH, "api_doc.txt")
USER_PROMPT_PATH = os.path.join(BASE_PATH, "user_prompt.txt")

# Define error log directory path
ERROR_LOG_DIR = os.path.join(BASE_PATH, 'test', 'errors')

def get_latest_error_log():
    """Get the latest error log file path. Returns None if no log files found."""
    try:
        log_files = glob.glob(os.path.join(ERROR_LOG_DIR, '**', '*.log'), recursive=True)
        if not log_files:
            return None
        return max(log_files, key=os.path.getmtime)
    except Exception:
        return None

# Generate a timestamp for the output files
timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

REPAIR_CODE_PATH = os.path.join(BASE_PATH, f"repair_code_{timestamp}.txt")
# REPAIR_CODE_PATH = "/home/apifix/agent/repair_code_2025-07-05_08-09-51.txt"
INTEGRATED_REPAIR_CODE_PATH = os.path.join(BASE_PATH, f"integrated_repair_code_{timestamp}.txt")