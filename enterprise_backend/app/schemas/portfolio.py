from pydantic import BaseModel
from typing import Optional, List
from decimal import Decimal
from datetime import datetime
from app.models.portfolio import PortfolioCategory, RiskLevel

# 投资组合相关模型
class PortfolioBase(BaseModel):
    name: str
    description: Optional[str] = None
    category: Optional[PortfolioCategory] = PortfolioCategory.CRYPTO
    risk_level: Optional[RiskLevel] = RiskLevel.MEDIUM
    is_public: Optional[bool] = False

class PortfolioCreate(PortfolioBase):
    pass

class PortfolioUpdate(PortfolioBase):
    name: Optional[str] = None

class PortfolioResponse(PortfolioBase):
    id: int
    user_id: int
    total_value: Optional[Decimal]
    total_profit_loss: Optional[Decimal]
    profit_loss_percentage: Optional[Decimal]
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True

# 投资组合项目相关模型
class PortfolioItemBase(BaseModel):
    token_id: int
    quantity: float
    purchase_price: Optional[float] = None
    current_price: Optional[float] = None

class PortfolioItemCreate(PortfolioItemBase):
    pass

class PortfolioItemUpdate(PortfolioItemBase):
    token_id: Optional[int] = None
    quantity: Optional[float] = None

class PortfolioItemResponse(PortfolioItemBase):
    id: int
    portfolio_id: int
    value: Optional[Decimal]
    profit_loss: Optional[Decimal]
    profit_loss_percentage: Optional[Decimal]
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True

# 自选列表相关模型
class WatchlistBase(BaseModel):
    name: str
    is_default: Optional[bool] = False

class WatchlistCreate(WatchlistBase):
    pass

class WatchlistUpdate(WatchlistBase):
    name: Optional[str] = None

class WatchlistResponse(WatchlistBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True

# 自选列表项目相关模型
class WatchlistItemBase(BaseModel):
    token_id: int
    custom_name: Optional[str] = None
    alert_price_above: Optional[float] = None
    alert_price_below: Optional[float] = None
    is_active: Optional[bool] = True

class WatchlistItemCreate(WatchlistItemBase):
    pass

class WatchlistItemUpdate(WatchlistItemBase):
    token_id: Optional[int] = None

class WatchlistItemResponse(WatchlistItemBase):
    id: int
    watchlist_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True