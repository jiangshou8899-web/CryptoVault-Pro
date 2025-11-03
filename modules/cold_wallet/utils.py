
import os
import json
from typing import Dict, Any
from datetime import datetime

def ensure_directory_exists(dir_path: str) -> None:
    """确保目录存在，不存在则创建"""
    if not os.path.exists(dir_path):
        os.makedirs(dir_path)

def save_json_file(file_path: str, data: Dict[str, Any]) -> None:
    """保存数据到JSON文件"""
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=2, default=str)

def load_json_file(file_path: str) -> Dict[str, Any]:
    """从JSON文件加载数据"""
    with open(file_path, 'r') as f:
        return json.load(f)

def get_current_timestamp() -> str:
    """获取当前时间戳字符串"""
    return datetime.now().isoformat()

def validate_private_key(private_key: str) -> bool:
    """验证私钥格式是否正确"""
    try:
        # 这里应该实现具体的私钥验证逻辑
        # 对于以太坊，可以验证长度和格式
        if private_key.startswith('0x'):
            private_key = private_key[2:]

        # 验证是否为有效的十六进制字符串
        int(private_key, 16)
        return len(private_key) == 64
    except ValueError:
        return False
