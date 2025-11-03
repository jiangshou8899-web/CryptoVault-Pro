import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# 创建测试数据库
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 覆盖依赖
def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(scope="module")
def test_db():
    """创建测试数据库"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

def test_user_flow(test_db):
    """测试完整的用户流程：注册 -> 登录 -> 获取资料"""
    # 1. 注册用户
    register_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "Test123!",
        "confirm_password": "Test123!"
    }
    
    response = client.post("/api/v1/auth/register", json=register_data)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True
    assert "user_id" in data["data"]
    
    # 2. 登录
    login_data = {
        "username_or_email": "testuser",
        "password": "Test123!"
    }
    
    response = client.post("/api/v1/auth/login", json=login_data)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True
    assert "access_token" in data["data"]
    assert "refresh_token" in data["data"]
    
    # 3. 获取用户资料
    token = data["data"]["access_token"]
    response = client.get(
        "/api/v1/users/profile",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True
    assert data["data"]["username"] == "testuser"
    assert data["data"]["email"] == "test@example.com"

def test_wallet_creation(test_db):
    """测试钱包创建"""
    # 先登录获取token
    login_data = {
        "username_or_email": "testuser",
        "password": "Test123!"
    }
    
    response = client.post("/api/v1/auth/login", json=login_data)
    token = response.json()["data"]["access_token"]
    
    # 创建钱包
    wallet_data = {
        "chain": "ethereum",
        "password": "WalletPass123!"
    }
    
    response = client.post(
        "/api/v1/wallets/create",
        json=wallet_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True
    assert "address" in data["data"]
    assert "private_key" in data["data"]