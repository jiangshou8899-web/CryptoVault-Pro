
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

class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"

class RecommendationType(str, Enum):
    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"
    WATCH = "watch"

class TimeFrame(str, Enum):
    ONE_HOUR = "1h"
    FOUR_HOURS = "4h"
    ONE_DAY = "1d"
    ONE_WEEK = "1w"
    ONE_MONTH = "1m"

class TokenInfo(BaseModel):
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

class TechnicalIndicator(BaseModel):
    name: str
    value: float
    signal: str  # "bullish", "bearish", "neutral"
    confidence: float  # 0-1

class TechnicalAnalysis(BaseModel):
    token_address: str
    chain: ChainType
    timestamp: datetime
    indicators: List[TechnicalIndicator]
    overall_signal: str  # "bullish", "bearish", "neutral"
    overall_score: Optional[float] = None  # 0-100
    support_levels: List[str]
    resistance_levels: List[str]
    trend_direction: str  # "uptrend", "downtrend", "sideways"
    volatility: str  # "low", "medium", "high"
    momentum: str  # "strong", "moderate", "weak"
    rsi: Optional[float] = None
    macd: Optional[Dict[str, Any]] = None
    bollinger_bands: Optional[Dict[str, Any]] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class SecurityIssue(BaseModel):
    severity: str  # "critical", "high", "medium", "low", "info"
    type: str
    description: str
    recommendation: Optional[str] = None

class ContractSecurityScore(BaseModel):
    token_address: str
    chain: ChainType
    timestamp: datetime
    overall_score: float  # 0-100
    risk_level: RiskLevel
    issues: List[SecurityIssue]
    contract_verified: bool
    owner_balance_ratio: Optional[float] = None
    honeypot_risk: Optional[float] = None
    buy_tax: Optional[float] = None
    sell_tax: Optional[float] = None
    can_take_back_ownership: Optional[bool] = None
    is_honeypot: Optional[bool] = None
    transfer_pausable: Optional[bool] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class SentimentSource(BaseModel):
    name: str
    score: float  # -1 to 1
    confidence: float  # 0-1
    mentions: int
    sample_posts: List[str]  # 示例帖子内容

class MarketSentiment(BaseModel):
    token_address: str
    chain: ChainType
    timestamp: datetime
    overall_score: float  # -1 to 1
    overall_sentiment: str  # "bullish", "bearish", "neutral"
    sources: List[SentimentSource]
    social_volume: int
    social_volume_change_24h: float
    trend: str  # "increasing", "decreasing", "stable"

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class RecommendationRequest(BaseModel):
    chain: ChainType
    risk_tolerance: RiskLevel = RiskLevel.MEDIUM
    investment_horizon: TimeFrame = TimeFrame.ONE_DAY
    investment_amount: Optional[str] = None
    exclude_tokens: Optional[List[str]] = None
    focus_areas: Optional[List[str]] = None  # 例如: ["defi", "gaming", "nft"]
    max_recommendations: int = Field(default=10, ge=1, le=50)

class TokenRecommendation(BaseModel):
    token_address: str
    token: Optional[TokenInfo] = None
    chain: ChainType
    recommendation_type: RecommendationType
    confidence: float  # 0-1
    score: float  # 0-100 综合评分
    expected_return: Optional[float] = None  # 预期回报率
    time_horizon: TimeFrame
    risk_level: RiskLevel
    reasoning: List[str]  # 推荐理由
    technical_score: Optional[float] = None  # 0-100
    security_score: Optional[float] = None  # 0-100
    sentiment_score: Optional[float] = None  # -1 to 1
    recommendation_id: Optional[str] = None
    created_at: datetime
    predicted_price: Optional[float] = None
    target_price: Optional[float] = None
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class RecommendationResponse(BaseModel):
    request_id: str
    recommendations: List[TokenRecommendation]
    generated_at: datetime
    model_version: str

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class AccuracyMetrics(BaseModel):
    model_name: str
    timeframe: str
    accuracy_rate: float  # 0-1
    precision: float  # 0-1
    recall: float  # 0-1
    f1_score: float  # 0-1
    total_recommendations: int
    correct_recommendations: int
    average_return: float
    updated_at: datetime

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class ModelPerformance(BaseModel):
    model_name: str
    version: str
    last_trained: datetime
    training_data_size: int
    validation_accuracy: float  # 0-1
    validation_loss: float
    metrics: Dict[str, float]  # 其他性能指标
    parameters: Dict[str, Any]  # 模型参数

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
