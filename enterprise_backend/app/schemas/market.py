from pydantic import BaseModel
from typing import Optional, List
from decimal import Decimal
from datetime import datetime
from app.models.crypto import BlockchainNetwork, TokenType

class TokenMarketDataResponse(BaseModel):
    id: int
    name: str
    symbol: str
    contract_address: Optional[str]
    blockchain: BlockchainNetwork
    token_type: TokenType
    decimals: int
    logo_url: Optional[str]
    price_usd: Optional[Decimal]
    price_btc: Optional[Decimal]
    market_cap: Optional[Decimal]
    volume_24h: Optional[Decimal]
    price_change_24h: Optional[Decimal]
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True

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

class MarketOverviewResponse(BaseModel):
    total_tokens: int
    total_market_cap: Decimal
    top_tokens: List[TokenMarketDataResponse]