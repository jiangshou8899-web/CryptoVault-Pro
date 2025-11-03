from sqlalchemy import Column, Integer, String, Boolean, DateTime, DECIMAL, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .base import BaseModel

class UserStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    SUSPENDED = "SUSPENDED"
    FROZEN = "FROZEN"
    DELETED = "DELETED"

class KYCStatus(str, enum.Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"

class User(BaseModel):
    __tablename__ = "users"
    
    # 基本信息
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    phone = Column(String(20), unique=True, nullable=True)
    password_hash = Column(String(255), nullable=False)
    
    # 个人资料
    real_name = Column(String(100), nullable=True)
    avatar_url = Column(String(255), nullable=True)
    bio = Column(String(500), nullable=True)
    
    # 认证状态
    email_verified = Column(Boolean, default=False)
    phone_verified = Column(Boolean, default=False)
    kyc_status = Column(Enum(KYCStatus), default=KYCStatus.PENDING)
    kyc_level = Column(Integer, default=1)
    
    # 用户等级
    user_level_id = Column(Integer, ForeignKey("user_levels.id"), nullable=True)
    vip_level = Column(Integer, default=0)
    membership_start_date = Column(DateTime, nullable=True)
    membership_expire_date = Column(DateTime, nullable=True)
    
    # 统计信息
    total_trading_volume = Column(DECIMAL(20, 8), default=0)
    total_transactions = Column(Integer, default=0)
    account_balance = Column(DECIMAL(20, 8), default=0)
    frozen_balance = Column(DECIMAL(20, 8), default=0)
    
    # 安全
    two_fa_enabled = Column(Boolean, default=False)
    two_fa_secret = Column(String(255), nullable=True)
    security_questions = Column(String(500), nullable=True)
    security_answers_hash = Column(String(500), nullable=True)
    
    # 推荐系统
    referral_code = Column(String(50), unique=True, nullable=True)
    referred_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    referral_count = Column(Integer, default=0)
    referral_rewards = Column(DECIMAL(20, 8), default=0)
    
    # 账户状态
    status = Column(Enum(UserStatus), default=UserStatus.ACTIVE, index=True)
    is_banned = Column(Boolean, default=False)
    ban_reason = Column(String(500), nullable=True)
    ban_until = Column(DateTime, nullable=True)
    
    # 时间戳
    last_login_at = Column(DateTime, nullable=True)
    
    # 关系
    referred_users = relationship("User", back_populates="referrer")
    referrer = relationship("User", remote_side=[id], back_populates="referred_users")
    user_level = relationship("UserLevel", back_populates="users")
    transactions = relationship("Transaction", back_populates="user")
    wallets = relationship("Wallet", back_populates="user")
    notifications = relationship("Notification", back_populates="user")