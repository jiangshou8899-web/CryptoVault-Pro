from sqlalchemy import Column, Integer, String, DECIMAL, DateTime, Boolean, ForeignKey, Index, Text, Enum, JSON
from sqlalchemy.orm import relationship
from .base import BaseModel
from datetime import datetime
import enum

class PortfolioCategory(str, enum.Enum):
    CRYPTO = "crypto"
    STOCK = "stock"
    COMMODITY = "commodity"
    FOREX = "forex"
    OTHER = "other"

class RiskLevel(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class Portfolio(BaseModel):
    """投资组合表"""
    __tablename__ = "portfolios"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    category = Column(Enum(PortfolioCategory), default=PortfolioCategory.CRYPTO)
    risk_level = Column(Enum(RiskLevel), default=RiskLevel.MEDIUM)
    is_public = Column(Boolean, default=False)
    total_value = Column(DECIMAL(30, 10), default=0)
    total_profit_loss = Column(DECIMAL(30, 10), default=0)
    profit_loss_percentage = Column(DECIMAL(10, 2), default=0)
    
    # 关系
    user = relationship("User", back_populates="portfolios")
    portfolio_items = relationship("PortfolioItem", back_populates="portfolio")

class PortfolioItem(BaseModel):
    """投资组合项目表"""
    __tablename__ = "portfolio_items"
    
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"), nullable=False)
    token_id = Column(Integer, ForeignKey("tokens.id"))
    quantity = Column(DECIMAL(38, 18), nullable=False)
    purchase_price = Column(DECIMAL(20, 10))
    current_price = Column(DECIMAL(20, 10))
    value = Column(DECIMAL(30, 10))
    profit_loss = Column(DECIMAL(30, 10))
    profit_loss_percentage = Column(DECIMAL(10, 2))
    
    # 关系
    portfolio = relationship("Portfolio", back_populates="portfolio_items")
    token = relationship("Token")

class Watchlist(BaseModel):
    """自选列表表"""
    __tablename__ = "watchlists"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    is_default = Column(Boolean, default=False)
    
    # 关系
    user = relationship("User", back_populates="watchlists")
    watchlist_items = relationship("WatchlistItem", back_populates="watchlist")

class WatchlistItem(BaseModel):
    """自选列表项目表"""
    __tablename__ = "watchlist_items"
    
    watchlist_id = Column(Integer, ForeignKey("watchlists.id"), nullable=False)
    token_id = Column(Integer, ForeignKey("tokens.id"), nullable=False)
    custom_name = Column(String(100))
    alert_price_above = Column(DECIMAL(20, 10))
    alert_price_below = Column(DECIMAL(20, 10))
    is_active = Column(Boolean, default=True)
    
    # 关系
    watchlist = relationship("Watchlist", back_populates="watchlist_items")
    token = relationship("Token")

# 为用户模型添加关系
from .user import User
User.portfolios = relationship("Portfolio", back_populates="user")
User.watchlists = relationship("Watchlist", back_populates="user")

# 创建索引
Index('ix_portfolios_user', Portfolio.user_id)
Index('ix_portfolio_items_portfolio', PortfolioItem.portfolio_id)
Index('ix_watchlists_user', Watchlist.user_id)
Index('ix_watchlist_items_watchlist', WatchlistItem.watchlist_id)