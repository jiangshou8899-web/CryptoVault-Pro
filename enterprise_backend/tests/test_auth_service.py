import pytest
from app.services.auth import AuthService
from app.utils.security import PasswordManager, TokenManager
from datetime import timedelta

def test_password_hashing():
    """测试密码哈希"""
    password = "TestPassword123!"
    hashed = PasswordManager.hash_password(password)
    assert PasswordManager.verify_password(password, hashed) == True
    assert PasswordManager.verify_password("WrongPassword", hashed) == False

def test_token_creation():
    """测试Token创建"""
    user_data = {"sub": 1}
    
    # 测试访问令牌
    access_token = TokenManager.create_access_token(user_data)
    assert access_token is not None
    assert isinstance(access_token, str)
    
    # 测试刷新令牌
    refresh_token = TokenManager.create_refresh_token(user_data)
    assert refresh_token is not None
    assert isinstance(refresh_token, str)

def test_token_verification():
    """测试Token验证"""
    user_data = {"sub": 1}
    
    # 创建并验证访问令牌
    access_token = TokenManager.create_access_token(user_data)
    verified_data = TokenManager.verify_token(access_token)
    assert verified_data is not None
    assert verified_data["user_id"] == 1
    assert verified_data["type"] == "access"
    
    # 创建并验证刷新令牌
    refresh_token = TokenManager.create_refresh_token(user_data)
    verified_data = TokenManager.verify_token(refresh_token)
    assert verified_data is not None
    assert verified_data["user_id"] == 1
    assert verified_data["type"] == "refresh"

def test_invalid_token_verification():
    """测试无效Token验证"""
    invalid_token = "invalid.token.string"
    verified_data = TokenManager.verify_token(invalid_token)
    assert verified_data is None

@pytest.mark.asyncio
async def test_authenticate_user(test_db, test_user):
    """测试用户认证"""
    # 测试有效凭据
    user = await AuthService.authenticate_user("testuser", "Test123!", test_db)
    assert user is not False
    assert user.id == test_user.id
    
    # 测试无效用户名
    user = await AuthService.authenticate_user("nonexistent", "Test123!", test_db)
    assert user == False
    
    # 测试无效密码
    user = await AuthService.authenticate_user("testuser", "WrongPassword", test_db)
    assert user == False

@pytest.mark.asyncio
async def test_create_user_tokens():
    """测试创建用户Tokens"""
    tokens = await AuthService.create_user_tokens(1)
    assert "access_token" in tokens
    assert "refresh_token" in tokens
    assert "token_type" in tokens
    assert tokens["token_type"] == "bearer"

@pytest.mark.asyncio
async def test_refresh_access_token(test_db):
    """测试刷新访问令牌"""
    # 创建刷新令牌
    refresh_token = TokenManager.create_refresh_token({"sub": 1})
    
    # 刷新访问令牌
    tokens = await AuthService.refresh_access_token(refresh_token)
    assert "access_token" in tokens
    assert "token_type" in tokens
    assert tokens["token_type"] == "bearer"

@pytest.mark.asyncio
async def test_refresh_access_token_invalid():
    """测试刷新访问令牌（无效令牌）"""
    with pytest.raises(Exception):
        await AuthService.refresh_access_token("invalid_token")