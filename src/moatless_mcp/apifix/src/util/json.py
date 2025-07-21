import json

def load_json_file(file_path: str):
    """
    读取json文件

    Parameters:
        file_path - json文件路径

    Returns: 
        json文件内容
    """
    
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)