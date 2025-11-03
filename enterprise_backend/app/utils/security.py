import bcrypt
import secrets
from jose import JWTError, jwt
from datetime import datetime, timedelta
import os

# JWT配置
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", 7))

class PasswordManager:
    """密码管理"""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """哈希密码"""
        salt = bcrypt.gensalt(rounds=12)
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, hash_value: str) -> bool:
        """验证密码"""
        return bcrypt.checkpw(password.encode('utf-8'), hash_value.encode('utf-8'))
    
    @staticmethod
    def generate_temp_password() -> str:
        """生成临时密码"""
        return secrets.token_urlsafe(16)

class TokenManager:
    """Token管理"""
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: timedelta = None):
        """创建访问Token"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire, "type": "access"})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def create_refresh_token(data: dict):
        """创建刷新Token"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        to_encode.update({"exp": expire, "type": "refresh"})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def verify_token(token: str):
        """验证Token"""
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            user_id: int = payload.get("sub")
            token_type: str = payload.get("type")
            
            if user_id is None or token_type is None:
                return None
            return {"user_id": user_id, "type": token_type}
        except JWTError:
            return None

# 为兼容性添加SecurityManager类
class SecurityManager(PasswordManager, TokenManager):
    """安全管理器 - 组合密码和Token管理功能"""
    pass