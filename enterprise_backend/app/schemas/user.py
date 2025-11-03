from pydantic import BaseModel, EmailStr, validator
from typing import Optional, List
from datetime import datetime
from enum import Enum

class UserStatus(str, Enum):
    ACTIVE = "ACTIVE"
    SUSPENDED = "SUSPENDED"
    FROZEN = "FROZEN"
    DELETED = "DELETED"

class KYCStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"

class UserRegisterRequest(BaseModel):
    """用户注册请求"""
    username: str
    email: EmailStr
    password: str
    confirm_password: str
    phone: Optional[str] = None
    referral_code: Optional[str] = None
    
    @validator('username')
    def username_alphanumeric(cls, v):
        assert v.isalnum() and 3 <= len(v) <= 50, '用户名必须是3-50个字母数字字符'
        return v
    
    @validator('password')
    def password_strong(cls, v):
        assert len(v) >= 8, '密码至少8个字符'
        assert any(c.isupper() for c in v), '密码必须包含大写字母'
        assert any(c.isdigit() for c in v), '密码必须包含数字'
        assert any(c in '!@#$%^&*' for c in v), '密码必须包含特殊字符'
        return v
    
    @validator('confirm_password')
    def passwords_match(cls, v, values):
        if 'password' in values and v != values['password']:
            raise ValueError('两次输入的密码不一致')
        return v

class UserLoginRequest(BaseModel):
    """用户登录请求"""
    username_or_email: str
    password: str
    remember_me: bool = False
    two_fa_code: Optional[str] = None

class UserProfile(BaseModel):
    """用户资料"""
    id: int
    username: str
    email: str
    real_name: Optional[str]
    avatar_url: Optional[str]
    bio: Optional[str]
    vip_level: int
    total_trading_volume: float
    total_transactions: int
    status: UserStatus
    created_at: datetime
    last_login_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class UserListResponse(BaseModel):
    """用户列表响应"""
    id: int
    username: str
    email: str
    real_name: Optional[str]
    avatar_url: Optional[str]
    vip_level: int
    total_trading_volume: float
    total_transactions: int
    status: UserStatus
    kyc_status: KYCStatus
    created_at: datetime
    last_login_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class UserUpdateRequest(BaseModel):
    """用户更新请求"""
    real_name: Optional[str] = None
    phone: Optional[str] = None
    bio: Optional[str] = None

class PasswordChangeRequest(BaseModel):
    """密码更改请求"""
    old_password: str
    new_password: str
    confirm_password: str
    
    @validator('new_password')
    def password_strong(cls, v):
        assert len(v) >= 8, '密码至少8个字符'
        assert any(c.isupper() for c in v), '密码必须包含大写字母'
        assert any(c.isdigit() for c in v), '密码必须包含数字'
        assert any(c in '!@#$%^&*' for c in v), '密码必须包含特殊字符'
        return v
    
    @validator('confirm_password')
    def passwords_match(cls, v, values):
        if 'new_password' in values and v != values['new_password']:
            raise ValueError('两次输入的密码不一致')
        return v

class UserSearchQuery(BaseModel):
    """用户搜索查询参数"""
    username: Optional[str] = None
    email: Optional[str] = None
    status: Optional[UserStatus] = None
    kyc_status: Optional[KYCStatus] = None
    min_vip_level: Optional[int] = None
    max_vip_level: Optional[int] = None