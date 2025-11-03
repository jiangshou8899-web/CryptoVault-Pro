import hashlib
import secrets
import re
from typing import Dict, Any, Optional
from app.utils.logger import logger

class SecurityEnhancer:
    """安全增强工具"""
    
    @staticmethod
    def generate_csrf_token() -> str:
        """生成CSRF令牌"""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def validate_csrf_token(request_token: str, session_token: str) -> bool:
        """验证CSRF令牌"""
        return secrets.compare_digest(request_token, session_token)
    
    @staticmethod
    def sanitize_input(input_str: str) -> str:
        """清理用户输入，防止XSS攻击"""
        # 移除潜在的危险字符
        sanitized = re.sub(r'[<>"\']', '', input_str)
        return sanitized.strip()
    
    @staticmethod
    def validate_password_strength(password: str) -> Dict[str, Any]:
        """验证密码强度"""
        errors = []
        
        if len(password) < 8:
            errors.append("密码长度至少8位")
        
        if not re.search(r"[A-Z]", password):
            errors.append("密码必须包含大写字母")
        
        if not re.search(r"[a-z]", password):
            errors.append("密码必须包含小写字母")
        
        if not re.search(r"\d", password):
            errors.append("密码必须包含数字")
        
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            errors.append("密码必须包含特殊字符")
        
        return {
            "is_valid": len(errors) == 0,
            "errors": errors
        }
    
    @staticmethod
    def hash_sensitive_data(data: str) -> str:
        """哈希敏感数据用于审计日志"""
        return hashlib.sha256(data.encode()).hexdigest()
    
    @staticmethod
    def rate_limit_check(
        ip_address: str, 
        request_type: str, 
        limit: int = 100, 
        window: int = 3600
    ) -> bool:
        """检查请求频率限制"""
        # 在实际实现中，这里应该使用Redis或其他缓存系统
        # 为了简化，我们只记录日志
        logger.info(f"速率限制检查: IP={ip_address}, 类型={request_type}")
        return True  # 允许请求
    
    @staticmethod
    def encrypt_sensitive_field(data: str, key: str) -> str:
        """加密敏感字段"""
        # 在实际实现中，应该使用适当的加密算法
        # 这里只是一个示例
        return f"encrypted_{hashlib.md5((data + key).encode()).hexdigest()}"
    
    @staticmethod
    def decrypt_sensitive_field(encrypted_data: str, key: str) -> str:
        """解密敏感字段"""
        # 在实际实现中，应该使用适当的解密算法
        # 这里只是一个示例，返回占位符
        return "decrypted_data"