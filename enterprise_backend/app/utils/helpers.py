import hashlib
import secrets
import string
from typing import Dict, Any, Optional
from datetime import datetime

class Helpers:
    """辅助工具"""
    
    @staticmethod
    def generate_referral_code(length: int = 8) -> str:
        """生成推荐码"""
        characters = string.ascii_uppercase + string.digits
        return ''.join(secrets.choice(characters) for _ in range(length))
    
    @staticmethod
    def generate_secure_token(length: int = 32) -> str:
        """生成安全令牌"""
        return secrets.token_urlsafe(length)
    
    @staticmethod
    def mask_email(email: str) -> str:
        """遮蔽邮箱地址"""
        if "@" not in email:
            return email
        
        local, domain = email.split("@")
        if len(local) <= 2:
            masked_local = "*" * len(local)
        else:
            masked_local = local[0] + "*" * (len(local) - 2) + local[-1]
        
        return f"{masked_local}@{domain}"
    
    @staticmethod
    def mask_phone(phone: str) -> str:
        """遮蔽电话号码"""
        if len(phone) < 10:
            return phone
        
        # 保留前3位和后2位
        return phone[:3] + "*" * (len(phone) - 5) + phone[-2:]
    
    @staticmethod
    def format_currency(amount: float, currency: str = "USD") -> str:
        """格式化货币"""
        # 简化的货币格式化
        return f"{amount:,.2f} {currency}"
    
    @staticmethod
    def calculate_level_progress(current_volume: float, current_level_min: float, 
                               next_level_min: float) -> float:
        """计算等级进度"""
        if next_level_min <= current_level_min:
            return 100.0
        
        progress = (current_volume - current_level_min) / (next_level_min - current_level_min) * 100
        return min(max(progress, 0), 100)
    
    @staticmethod
    def deep_merge_dicts(dict1: Dict[str, Any], dict2: Dict[str, Any]) -> Dict[str, Any]:
        """深度合并字典"""
        result = dict1.copy()
        
        for key, value in dict2.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = Helpers.deep_merge_dicts(result[key], value)
            else:
                result[key] = value
        
        return result

# 创建辅助工具实例
helpers = Helpers()