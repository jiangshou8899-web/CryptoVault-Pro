import pytest
from sqlalchemy.orm import Session
from app.models.portfolio import Portfolio, PortfolioItem, Watchlist, WatchlistItem
from app.models.user import User
from app.models.crypto import Token
from app.schemas.portfolio import PortfolioCreate, PortfolioItemCreate, WatchlistCreate, WatchlistItemCreate

def test_create_portfolio(db: Session):
    # 创建测试用户
    user = User(
        username="testuser",
        email="test@example.com",
        hashed_password="hashed_password"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # 创建投资组合
    portfolio_data = PortfolioCreate(
        name="Test Portfolio",
        description="A test portfolio",
        category="crypto",
        risk_level="medium"
    )
    
    portfolio = Portfolio(**portfolio_data.dict(), user_id=user.id)
    db.add(portfolio)
    db.commit()
    db.refresh(portfolio)
    
    assert portfolio.name == "Test Portfolio"
    assert portfolio.user_id == user.id
    assert portfolio.total_value == 0

def test_create_portfolio_item(db: Session):
    # 创建测试用户
    user = User(
        username="testuser2",
        email="test2@example.com",
        hashed_password="hashed_password"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # 创建投资组合
    portfolio = Portfolio(
        name="Test Portfolio 2",
        user_id=user.id
    )
    db.add(portfolio)
    db.commit()
    db.refresh(portfolio)
    
    # 创建代币
    token = Token(
        name="Bitcoin",
        symbol="BTC",
        blockchain="bitcoin",
        token_type="native"
    )
    db.add(token)
    db.commit()
    db.refresh(token)
    
    # 创建投资组合项目
    item_data = PortfolioItemCreate(
        token_id=token.id,
        quantity=1.5,
        purchase_price=45000.0
    )
    
    item = PortfolioItem(**item_data.dict(), portfolio_id=portfolio.id)
    db.add(item)
    db.commit()
    db.refresh(item)
    
    assert item.portfolio_id == portfolio.id
    assert item.token_id == token.id
    assert item.quantity == 1.5

def test_create_watchlist(db: Session):
    # 创建测试用户
    user = User(
        username="testuser3",
        email="test3@example.com",
        hashed_password="hashed_password"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # 创建自选列表
    watchlist_data = WatchlistCreate(
        name="Test Watchlist",
        is_default=True
    )
    
    watchlist = Watchlist(**watchlist_data.dict(), user_id=user.id)
    db.add(watchlist)
    db.commit()
    db.refresh(watchlist)
    
    assert watchlist.name == "Test Watchlist"
    assert watchlist.user_id == user.id
    assert watchlist.is_default == True

def test_create_watchlist_item(db: Session):
    # 创建测试用户
    user = User(
        username="testuser4",
        email="test4@example.com",
        hashed_password="hashed_password"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # 创建自选列表
    watchlist = Watchlist(
        name="Test Watchlist 2",
        user_id=user.id
    )
    db.add(watchlist)
    db.commit()
    db.refresh(watchlist)
    
    # 创建代币
    token = Token(
        name="Ethereum",
        symbol="ETH",
        blockchain="ethereum",
        token_type="native"
    )
    db.add(token)
    db.commit()
    db.refresh(token)
    
    # 创建自选列表项目
    item_data = WatchlistItemCreate(
        token_id=token.id,
        custom_name="Ethereum Custom",
        alert_price_above=3000.0,
        alert_price_below=2000.0
    )
    
    item = WatchlistItem(**item_data.dict(), watchlist_id=watchlist.id)
    db.add(item)
    db.commit()
    db.refresh(item)
    
    assert item.watchlist_id == watchlist.id
    assert item.token_id == token.id
    assert item.custom_name == "Ethereum Custom"
    assert item.alert_price_above == 3000.0