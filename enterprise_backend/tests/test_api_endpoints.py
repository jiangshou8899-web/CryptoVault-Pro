import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.utils.security import PasswordManager

client = TestClient(app)

def test_root_endpoint():
    """测试根端点"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data
    assert "status" in data

def test_health_check():
    """测试健康检查端点"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"

def test_register_user():
    """测试用户注册"""
    response = client.post("/api/v1/auth/register", json={
        "username": "newuser",
        "email": "newuser@example.com",
        "password": "Test123!",
        "confirm_password": "Test123!",
        "phone": "1234567890"
    })
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "user_id" in data

def test_register_user_password_mismatch():
    """测试用户注册（密码不匹配）"""
    response = client.post("/api/v1/auth/register", json={
        "username": "newuser2",
        "email": "newuser2@example.com",
        "password": "Test123!",
        "confirm_password": "Test123!4",
        "phone": "1234567891"
    })
    assert response.status_code == 422

def test_register_existing_username():
    """测试注册已存在的用户名"""
    # 先注册一个用户
    client.post("/api/v1/auth/register", json={
        "username": "existinguser",
        "email": "existing1@example.com",
        "password": "Test123!",
        "confirm_password": "Test123!"
    })
    
    # 尝试再次注册相同用户名
    response = client.post("/api/v1/auth/register", json={
        "username": "existinguser",
        "email": "existing2@example.com",
        "password": "Test123!",
        "confirm_password": "Test123!"
    })
    assert response.status_code == 400

def test_login_user():
    """测试用户登录"""
    # 先注册用户
    client.post("/api/v1/auth/register", json={
        "username": "loginuser",
        "email": "loginuser@example.com",
        "password": "Test123!",
        "confirm_password": "Test123!"
    })
    
    # 登录
    response = client.post("/api/v1/auth/login", json={
        "username_or_email": "loginuser",
        "password": "Test123!"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert "user" in data
    assert data["user"]["username"] == "loginuser"

def test_login_invalid_credentials():
    """测试使用无效凭据登录"""
    response = client.post("/api/v1/auth/login", json={
        "username_or_email": "nonexistent",
        "password": "WrongPassword"
    })
    assert response.status_code == 401