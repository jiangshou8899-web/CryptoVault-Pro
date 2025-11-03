import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models.user import User
from app.models.admin import Admin
from app.models.level import UserLevel
from app.utils.security import PasswordManager
import os

# 设置测试数据库
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="module")
def test_db():
    """创建测试数据库"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    
    # 创建测试用户等级
    levels_data = [
        {"name": "Bronze", "level": 1, "min_trading_volume": 0},
        {"name": "Silver", "level": 2, "min_trading_volume": 10000},
        {"name": "Gold", "level": 3, "min_trading_volume": 100000},
        {"name": "Platinum", "level": 4, "min_trading_volume": 1000000},
        {"name": "Diamond", "level": 5, "min_trading_volume": 10000000}
    ]
    
    for level_data in levels_data:
        level = UserLevel(**level_data)
        db.add(level)
    
    db.commit()
    yield db
    db.close()
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def test_user(test_db):
    """创建测试用户"""
    user = User(
        username="testuser",
        email="test@example.com",
        password_hash=PasswordManager.hash_password("Test123!"),
        user_level_id=1
    )
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)
    return user

@pytest.fixture(scope="function")
def test_admin(test_db, test_user):
    """创建测试管理员"""
    admin = Admin(
        user_id=test_user.id,
        admin_level="ADMIN",
        can_approve_kyc=True,
        can_ban_users=True,
        can_manage_admins=True
    )
    test_db.add(admin)
    test_db.commit()
    test_db.refresh(admin)
    return admin