import requests
import json

def call_error_extractor(version: str, project_name: str) -> dict:
    """
    调用error_extractor接口，获取错误信息

    Args:
    - version: 版本, new / old
    - project_name: 项目名称

    Returns:
    - dict: 错误信息
        - success: 编译是否成功
        - output: 编译输出
        - errorCount: 错误数量
        - errorLogPath: 错误日志路径
    """
    url = "http://127.0.0.1:8080/compile"
    headers = {
        "Content-Type": "application/json"
    }
    payload = {
        "version": version,
        "projectName": project_name
    }
    try:
        response = requests.post(url, data=json.dumps(payload), headers=headers)
        return response.json()
    except Exception as e:
        print(f"Error: {e}")
        return {"success": False, "errorCount": -1, "error": str(e)}

    
    
        