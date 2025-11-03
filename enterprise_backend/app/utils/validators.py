import re
from typing import Optional
from app.core.config import settings

class Validators:
    """验证器工具"""
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """验证邮箱格式"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """验证电话号码格式"""
        # 简化的电话号码验证，支持国际格式
        pattern = r'^\+?[1-9]\d{1,14}$'
        return re.match(pattern, phone) is not None
    
    @staticmethod
    def validate_username(username: str) -> bool:
        """验证用户名格式"""
        # 用户名只能包含字母、数字、下划线，长度3-20个字符
        pattern = r'^[a-zA-Z0-9_]{3,20}$'
        return re.match(pattern, username) is not None
    
    @staticmethod
    def validate_password(password: str) -> bool:
        """验证密码强度"""
        if len(password) < settings.PASSWORD_MIN_LENGTH:
            return False
        
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password)
        
        return all([has_upper, has_lower, has_digit, has_special])
    
    @staticmethod
    def validate_currency(currency: str) -> bool:
        """验证货币代码"""
        # 简化的货币代码验证（ISO 4217标准）
        pattern = r'^[A-Z]{3}$'
        return re.match(pattern, currency) is not None
    
    @staticmethod
    def validate_address(address: str) -> bool:
        """验证地址格式"""
        # 简化的地址验证
        return len(address.strip()) > 0 and len(address.strip()) <= 255

# 创建验证器实例
validators = Validators()