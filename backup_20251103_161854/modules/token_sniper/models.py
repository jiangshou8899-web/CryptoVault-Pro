
from typing import List, Dict, Optional, Any, Union
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class ChainType(str, Enum):
    ETHEREUM = "ethereum"
    BSC = "bsc"
    POLYGON = "polygon"
    ARBITRUM = "arbitrum"
    AVALANCHE = "avalanche"
    SOLANA = "solana"
    FANTOM = "fantom"

class EventType(str, Enum):
    NEW_PAIR = "new_pair"
    NEW_TOKEN = "new_token"
    LIQUIDITY_ADDED = "liquidity_added"
    LARGE_BUY = "large_buy"
    SELL_PRESSURE = "sell_pressure"

class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"

class SniperStatus(str, Enum):
    PENDING = "pending"
    EXECUTED = "executed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class TokenInfo(BaseModel):
    address: str
    symbol: str
    name: str
    decimals: int
    chain: ChainType
    logo_uri: Optional[str] = None
    total_supply: Optional[str] = None
    creation_time: Optional[datetime] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class TokenEvent(BaseModel):
    id: str
    event_type: EventType
    token: TokenInfo
    pair_address: Optional[str] = None
    base_token: Optional[str] = None  # 通常是ETH, BNB等
    liquidity_amount: Optional[str] = None
    timestamp: datetime
    block_number: Optional[int] = None
    transaction_hash: Optional[str] = None
    source: str  # 事件来源，如"uniswap", "pancakeswap"等

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class HoneypotFeature(BaseModel):
    name: str
    detected: bool
    confidence: float  # 0-1
    description: str

class HoneypotDetection(BaseModel):
    token_address: str
    chain: ChainType
    is_honeypot: bool
    risk_score: float  # 0-100
    features: List[HoneypotFeature]
    buy_tax: Optional[float] = None
    sell_tax: Optional[float] = None
    transfer_tax: Optional[float] = None
    can_buy: bool
    can_sell: bool
    timestamp: datetime

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class RiskFactor(BaseModel):
    name: str
    value: float  # 0-1
    weight: float  # 0-1
    description: str

class RiskAssessment(BaseModel):
    token_address: str
    chain: ChainType
    overall_risk_score: float  # 0-100
    risk_level: RiskLevel
    factors: List[RiskFactor]
    recommendation: str
    timestamp: datetime

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class SniperConfig(BaseModel):
    auto_sniper_enabled: bool = False
    max_gas_price_gwei: float = 50.0
    max_slippage_percent: float = 5.0
    min_liquidity_eth: float = 1.0
    max_buy_amount_eth: float = 0.5
    risk_threshold: float = 70.0  # 只狙击风险评分低于此值的代币
    honeypot_threshold: float = 30.0  # 只狙击蜜罐评分低于此值的代币
    chains_to_monitor: List[ChainType] = [ChainType.ETHEREUM, ChainType.BSC]
    dexes_to_monitor: List[str] = ["uniswap", "pancakeswap"]
    sell_profit_threshold: float = 100.0  # 利润达到此百分比时自动卖出
    sell_loss_threshold: float = 50.0  # 亏损达到此百分比时自动卖出
    sell_time_limit_minutes: int = 60  # 持有时间超过此限制时自动卖出

class SniperRequest(BaseModel):
    token_address: str
    chain: ChainType
    amount_in: str  # 以基础代币计，如ETH, BNB
    max_slippage: float = Field(default=5.0, ge=0, le=50)
    gas_price_gwei: Optional[float] = None
    auto_sell: bool = True
    sell_profit_threshold: Optional[float] = None
    sell_loss_threshold: Optional[float] = None
    sell_time_limit_minutes: Optional[int] = None

class SniperResponse(BaseModel):
    request_id: str
    status: SniperStatus
    token_address: str
    chain: ChainType
    amount_in: str
    amount_out: Optional[str] = None
    transaction_hash: Optional[str] = None
    gas_used: Optional[str] = None
    gas_price: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
    executed_at: Optional[datetime] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class SniperStatistics(BaseModel):
    total_snipes: int
    successful_snipes: int
    failed_snipes: int
    success_rate: float
    average_gas_cost: str
    total_gas_cost: str
    total_profit_loss: str
    biggest_profit: str
    biggest_loss: str
    average_holding_time_minutes: float
    timeframe: str
    generated_at: datetime

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class SniperPosition(BaseModel):
    id: str
    token_address: str
    chain: ChainType
    amount_in: str
    amount_out: Optional[str] = None
    current_value: Optional[str] = None
    profit_loss: Optional[str] = None
    profit_loss_percent: Optional[float] = None
    status: SniperStatus
    auto_sell_configured: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
