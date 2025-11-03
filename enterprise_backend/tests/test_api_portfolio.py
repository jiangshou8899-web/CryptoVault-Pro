import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.main import app
from app.models.user import User
from app.models.portfolio import Portfolio, PortfolioItem, Watchlist, WatchlistItem
from app.models.crypto import Token

client = TestClient(app)

@pytest.fixture
def auth_headers(db: Session):
    # 创建测试用户
    user = User(
        username="testuser",
        email="test@example.com",
        hashed_password="$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW"  # password
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # 获取认证token
    response = client.post("/api/v1/auth/login", data={
        "username": "testuser",
        "password": "password"
    })
    
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_create_portfolio(db: Session, auth_headers):
    portfolio_data = {
        "name": "Test API Portfolio",
        "description": "A test portfolio created via API",
        "category": "crypto",
        "risk_level": "medium"
    }
    
    response = client.post("/api/v1/portfolio/", json=portfolio_data, headers=auth_headers)
    assert response.status_code == 200
    
    data = response.json()
    assert data["name"] == "Test API Portfolio"
    assert data["description"] == "A test portfolio created via API"

def test_get_portfolios(db: Session, auth_headers):
    # 创建测试投资组合
    user = db.query(User).filter(User.username == "testuser").first()
    
    portfolio = Portfolio(
        name="Test Portfolio for List",
        user_id=user.id
    )
    db.add(portfolio)
    db.commit()
    
    response = client.get("/api/v1/portfolio/", headers=auth_headers)
    assert response.status_code == 200
    
    data = response.json()
    assert len(data) >= 1
    assert any(p["name"] == "Test Portfolio for List" for p in data)

def test_create_watchlist(db: Session, auth_headers):
    watchlist_data = {
        "name": "Test API Watchlist",
        "is_default": False
    }
    
    response = client.post("/api/v1/portfolio/watchlists", json=watchlist_data, headers=auth_headers)
    assert response.status_code == 200
    
    data = response.json()
    assert data["name"] == "Test API Watchlist"
    assert data["is_default"] == False

def test_get_watchlists(db: Session, auth_headers):
    # 创建测试自选列表
    user = db.query(User).filter(User.username == "testuser").first()
    
    watchlist = Watchlist(
        name="Test Watchlist for List",
        user_id=user.id
    )
    db.add(watchlist)
    db.commit()
    
    response = client.get("/api/v1/portfolio/watchlists", headers=auth_headers)
    assert response.status_code == 200
    
    data = response.json()
    assert len(data) >= 1
    assert any(w["name"] == "Test Watchlist for List" for w in data)