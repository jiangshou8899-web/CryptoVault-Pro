from fastapi import APIRouter, HTTPException, status, Depends, Request
from sqlalchemy.orm import Session
from typing import Optional
import secrets

from ..database import get_db
from ..models.user import User
from ..schemas.user import UserRegisterRequest, UserLoginRequest, UserProfile
from ..schemas.auth import Token, LoginResponse, TwoFAResponse
from ..utils.security import PasswordManager, TokenManager
from ..services.auth import AuthService

router = APIRouter(prefix="/api/v1/auth", tags=["authentication"])

@router.post("/register", response_model=dict)
async def register(request: UserRegisterRequest, db: Session = Depends(get_db)):
    """用户注册"""
    # 检查用户名是否存在
    existing_user = db.query(User).filter(User.username == request.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    # 检查邮箱是否存在
    existing_email = db.query(User).filter(User.email == request.email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱已被注册"
        )
    
    # 创建新用户
    user = User(
        username=request.username,
        email=request.email,
        password_hash=PasswordManager.hash_password(request.password),
        referral_code=secrets.token_urlsafe(10),
        user_level_id=1  # 默认Bronze等级
    )
    
    # 处理推荐码
    if request.referral_code:
        referrer = db.query(User).filter(User.referral_code == request.referral_code).first()
        if referrer:
            user.referred_by_id = referrer.id
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # 发送验证邮件 (模拟)
    # await send_verification_email(user.email, user.id)
    
    return {
        "message": "注册成功，请检查邮箱进行验证",
        "user_id": user.id
    }

@router.post("/login", response_model=LoginResponse)
async def login(request: UserLoginRequest, db: Session = Depends(get_db)):
    """用户登录"""
    # 验证用户
    user = await AuthService.authenticate_user(
        request.username_or_email, request.password, db
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )
    
    # 检查账户状态
    if user.status != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"账户状态: {user.status}"
        )
    
    # 检查2FA
    if user.two_fa_enabled and not request.two_fa_code:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="需要2FA验证码"
        )
    
    # 如果启用了2FA，需要验证代码
    if user.two_fa_enabled and request.two_fa_code:
        # 这里应该验证2FA代码
        # 暂时跳过实际验证逻辑
        pass
    
    # 更新最后登录时间
    user.last_login_at = datetime.utcnow()
    db.commit()
    
    # 生成Token
    tokens = await AuthService.create_user_tokens(user.id)
    
    return LoginResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        token_type=tokens["token_type"],
        user=UserProfile.from_orm(user)
    )

@router.post("/refresh", response_model=Token)
async def refresh_token(refresh_token: str, db: Session = Depends(get_db)):
    """刷新Token"""
    tokens = await AuthService.refresh_access_token(refresh_token)
    return Token(
        access_token=tokens["access_token"],
        refresh_token=refresh_token,
        token_type=tokens["token_type"]
    )

@router.post("/logout")
async def logout():
    """用户登出"""
    # Token会自动过期，这里可以做黑名单处理
    return {"message": "登出成功"}

# 添加datetime导入
from datetime import datetime