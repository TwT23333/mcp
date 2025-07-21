import yaml
from pathlib import Path

def load_myconfig(config_path: Path):
    """
    加载 YAML 格式的配置文件

    Parameters:
        config_path - 配置文件路径

    Returns:
        配置文件内容
    """
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    return config
