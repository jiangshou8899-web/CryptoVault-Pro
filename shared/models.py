from enum import Enum
from typing import List, Optional
from pydantic import BaseModel

class ChainType(str, Enum):
    """链类型枚举"""
    ETHEREUM = "ethereum"
    BSC = "bsc"
    POLYGON = "polygon"
    ARBITRUM = "arbitrum"
    AVALANCHE = "avalanche"
    SOLANA = "solana"
    FANTOM = "fantom"

class UserStatus(str, Enum):
    """用户状态枚举"""
    ACTIVE = "active"
    SUSPENDED = "suspended"
    FROZEN = "frozen"
    DELETED = "deleted"

class KYCStatus(str, Enum):
    """KYC状态枚举"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

class TokenInfo(BaseModel):
    """代币信息模型"""
    address: str
    symbol: str
    name: str
    decimals: int
    chain: ChainType
    logo_uri: Optional[str] = None
    price: Optional[str] = None
    market_cap: Optional[str] = None
    volume_24h: Optional[str] = None
    price_change_24h: Optional[float] = None

class UserInfo(BaseModel):
    """用户信息模型"""
    id: int
    username: str
    email: str
    real_name: Optional[str] = None
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    vip_level: int
    total_trading_volume: float
    total_transactions: int
    status: UserStatus
    kyc_status: KYCStatus
    created_at: str
    last_login_at: Optional[str] = None