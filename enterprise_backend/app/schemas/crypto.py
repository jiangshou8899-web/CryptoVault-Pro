from pydantic import BaseModel
from typing import Optional, List
from decimal import Decimal
from datetime import datetime
from app.models.crypto import BlockchainNetwork, TokenType, OrderType, OrderStatus

# 代币相关模型
class TokenBase(BaseModel):
    name: str
    symbol: str
    contract_address: Optional[str] = None
    blockchain: BlockchainNetwork
    token_type: TokenType
    decimals: Optional[int] = 18
    logo_url: Optional[str] = None

class TokenCreate(TokenBase):
    pass

class TokenUpdate(TokenBase):
    name: Optional[str] = None
    symbol: Optional[str] = None
    contract_address: Optional[str] = None
    blockchain: Optional[BlockchainNetwork] = None
    token_type: Optional[TokenType] = None
    decimals: Optional[int] = None
    logo_url: Optional[str] = None

class TokenResponse(TokenBase):
    id: int
    is_active: bool
    price_usd: Optional[Decimal]
    price_btc: Optional[Decimal]
    market_cap: Optional[Decimal]
    volume_24h: Optional[Decimal]
    price_change_24h: Optional[Decimal]
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True

# 订单相关模型
class OrderBase(BaseModel):
    token_id: int
    wallet_id: int
    order_type: OrderType
    amount: float
    price: float

class OrderCreate(OrderBase):
    pass

class OrderResponse(OrderBase):
    id: int
    user_id: int
    total_value: Decimal
    fee: Decimal
    status: OrderStatus
    tx_hash: Optional[str]
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True

# 价格历史模型
class PriceHistoryResponse(BaseModel):
    id: int
    token_id: int
    price_usd: Decimal
    price_btc: Optional[Decimal]
    volume_24h: Optional[Decimal]
    market_cap: Optional[Decimal]
    timestamp: datetime

    class Config:
        orm_mode = True

# 钱包地址模型
class WalletAddressBase(BaseModel):
    address: str
    blockchain: BlockchainNetwork
    label: Optional[str] = None
    is_blocked: Optional[bool] = False
    risk_score: Optional[int] = 0

class WalletAddressCreate(WalletAddressBase):
    pass

class WalletAddressResponse(WalletAddressBase):
    id: int
    last_activity: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True