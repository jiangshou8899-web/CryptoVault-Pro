from fastapi import HTTPException, status, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.user import User
from ..utils.security import PasswordManager, TokenManager
from ..schemas.user import UserLoginRequest
from datetime import datetime, timedelta
import secrets

class AuthService:
    """认证服务"""
    
    @staticmethod
    async def authenticate_user(username_or_email: str, password: str, db: Session):
        """验证用户"""
        user = db.query(User).filter(
            (User.username == username_or_email) | (User.email == username_or_email)
        ).first()
        
        if not user:
            return False
        if not PasswordManager.verify_password(password, user.password_hash):
            return False
        return user
    
    @staticmethod
    async def create_user_tokens(user_id: int):
        """创建用户Tokens"""
        access_token = TokenManager.create_access_token(
            data={"sub": user_id}, 
            expires_delta=timedelta(minutes=30)
        )
        refresh_token = TokenManager.create_refresh_token(data={"sub": user_id})
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
    
    @staticmethod
    async def refresh_access_token(refresh_token: str):
        """刷新访问令牌"""
        token_data = TokenManager.verify_token(refresh_token)
        if not token_data or token_data["type"] != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无效的刷新令牌"
            )
        
        access_token = TokenManager.create_access_token(
            data={"sub": token_data["user_id"]}
        )
        return {"access_token": access_token, "token_type": "bearer"}
    
    @staticmethod
    async def get_current_user(token: str, db: Session):
        """获取当前用户"""
        token_data = TokenManager.verify_token(token)
        if not token_data or token_data["type"] != "access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无效的访问令牌"
            )
        
        user = db.query(User).filter(User.id == token_data["user_id"]).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户不存在"
            )
        return user
    
    @staticmethod
    async def get_current_admin(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
        """获取当前管理员"""
        from ..models.admin import Admin
        admin = db.query(Admin).filter(Admin.user_id == current_user.id).first()
        if not admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="需要管理员权限"
            )
        return admin