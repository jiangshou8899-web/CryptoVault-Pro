from sqlalchemy.orm import Session
from app.models.user import User
from app.core.security import security
from app.utils.cache import cache_result
from typing import Optional

class UserService:
    """用户服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    @cache_result(expire=1800)  # 缓存30分钟
    def get_user(self, user_id: int) -> Optional[User]:
        """获取用户"""
        return self.db.query(User).filter(User.id == user_id).first()
    
    @cache_result(expire=1800)  # 缓存30分钟
    def get_user_by_username(self, username: str) -> Optional[User]:
        """根据用户名获取用户"""
        return self.db.query(User).filter(User.username == username).first()
    
    @cache_result(expire=1800)  # 缓存30分钟
    def get_user_by_email(self, email: str) -> Optional[User]:
        """根据邮箱获取用户"""
        return self.db.query(User).filter(User.email == email).first()
    
    def authenticate_user(self, username_or_email: str, password: str) -> Optional[User]:
        """认证用户"""
        # 根据用户名或邮箱查找用户
        user = self.get_user_by_username(username_or_email)
        if not user:
            user = self.get_user_by_email(username_or_email)
        
        # 验证用户和密码
        if not user or not security.verify_password(password, user.password_hash):
            return None
        
        # 更新最后登录时间
        user.last_login_at = None
        self.db.commit()
        
        return user
    
    def change_password(self, user_id: int, new_password: str) -> bool:
        """更改密码"""
        db_user = self.get_user(user_id)
        if not db_user:
            return False
        
        # 哈希新密码
        hashed_password = security.hash_password(new_password)
        db_user.password_hash = hashed_password
        
        self.db.commit()
        return True
    
    def validate_password_strength(self, password: str) -> bool:
        """验证密码强度"""
        return security.validate_password_strength(password)

# 创建服务实例的工厂函数
def get_user_service(db: Session):
    return UserService(db)