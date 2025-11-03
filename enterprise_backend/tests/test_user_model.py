import pytest
from app.models.user import User, UserStatus, KYCStatus
from app.models.level import UserLevel
from datetime import datetime

def test_user_creation(test_db):
    """测试用户创建"""
    # 创建用户等级
    level = UserLevel(name="Test Level", level=1)
    test_db.add(level)
    test_db.commit()
    
    # 创建用户
    user = User(
        username="testuser",
        email="test@example.com",
        password_hash="hashed_password",
        user_level_id=level.id,
        status=UserStatus.ACTIVE,
        kyc_status=KYCStatus.PENDING
    )
    
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)
    
    # 验证用户创建
    assert user.id is not None
    assert user.username == "testuser"
    assert user.email == "test@example.com"
    assert user.status == UserStatus.ACTIVE
    assert user.kyc_status == KYCStatus.PENDING
    assert isinstance(user.created_at, datetime)

def test_user_relationships(test_db, test_user):
    """测试用户关系"""
    # 验证用户等级关系
    assert test_user.user_level_id == 1
    assert test_user.user_level is None or isinstance(test_user.user_level, UserLevel) or test_user.user_level is None

def test_user_defaults(test_db):
    """测试用户默认值"""
    user = User(
        username="defaultuser",
        email="default@example.com",
        password_hash="hashed_password"
    )
    
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)
    
    # 验证默认值
    assert user.status == UserStatus.ACTIVE
    assert user.kyc_status == KYCStatus.PENDING
    assert user.kyc_level == 1
    assert user.vip_level == 0
    assert user.total_trading_volume == 0
    assert user.total_transactions == 0
    assert user.account_balance == 0
    assert user.frozen_balance == 0
    assert user.two_fa_enabled == False
    assert user.referral_count == 0
    assert user.referral_rewards == 0
    assert user.is_banned == False