from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from decimal import Decimal

from app.database import get_db
from app.models.crypto import Token, PriceHistory
from app.schemas.market import (
    TokenMarketDataResponse,
    PriceHistoryResponse,
    MarketOverviewResponse
)

router = APIRouter(prefix="/market", tags=["市场数据"])

@router.get("/tokens", response_model=List[TokenMarketDataResponse])
def get_tokens_market_data(
    skip: int = 0,
    limit: int = 100,
    blockchain: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取代币市场数据"""
    query = db.query(Token).filter(Token.is_active == True)
    
    if blockchain:
        query = query.filter(Token.blockchain == blockchain)
    
    tokens = query.offset(skip).limit(limit).all()
    return tokens

@router.get("/tokens/{token_id}/price-history", response_model=List[PriceHistoryResponse])
def get_token_price_history(
    token_id: int,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """获取代币价格历史"""
    # 这里应该实现实际的价格历史查询逻辑
    # 为简化示例，我们返回空列表
    return []

@router.get("/overview", response_model=MarketOverviewResponse)
def get_market_overview(
    db: Session = Depends(get_db)
):
    """获取市场概览"""
    # 获取市场统计数据
    total_tokens = db.query(Token).filter(Token.is_active == True).count()
    
    # 获取前10个代币按市值排序
    top_tokens = db.query(Token).filter(Token.is_active == True).order_by(Token.market_cap.desc()).limit(10).all()
    
    return {
        "total_tokens": total_tokens,
        "total_market_cap": sum(token.market_cap or 0 for token in top_tokens),
        "top_tokens": top_tokens
    }

@router.get("/trending", response_model=List[TokenMarketDataResponse])
def get_trending_tokens(
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """获取热门代币"""
    # 按24小时价格变化排序获取热门代币
    tokens = db.query(Token).filter(Token.is_active == True).order_by(Token.price_change_24h.desc()).limit(limit).all()
    return tokens