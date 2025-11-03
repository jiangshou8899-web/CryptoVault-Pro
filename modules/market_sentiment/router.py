"""
市场热度分析API路由
"""
from fastapi import APIRouter, HTTPException, status, Query
from typing import Dict, Any
from utils.logger import logger
from .sentiment_analyzer import MarketSentimentAnalyzer

router = APIRouter()
sentiment_analyzer = MarketSentimentAnalyzer()


@router.get("/analyze")
async def analyze_market_sentiment(
    token_symbol: str = Query(..., description="代币符号"),
    token_address: str = Query(..., description="代币地址"),
    chain: str = Query("ethereum", description="链名称")
):
    """综合分析市场热度"""
    try:
        result = await sentiment_analyzer.analyze_market_sentiment(
            token_symbol=token_symbol,
            token_address=token_address,
            chain=chain
        )
        return result
    except Exception as e:
        logger.error(f"市场热度分析失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"市场热度分析失败: {str(e)}"
        )


@router.get("/twitter/{keyword}")
async def get_twitter_mentions(
    keyword: str,
    hours: int = Query(24, description="时间范围（小时）")
):
    """获取Twitter提及量"""
    try:
        result = await sentiment_analyzer.twitter.get_mentions(keyword, hours)
        return result
    except Exception as e:
        logger.error(f"Twitter分析失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Twitter分析失败: {str(e)}"
        )


@router.get("/telegram/{group_id}")
async def get_telegram_activity(
    group_id: str,
    hours: int = Query(24, description="时间范围（小时）")
):
    """获取Telegram群组活跃度"""
    try:
        result = await sentiment_analyzer.telegram.get_group_activity(group_id, hours)
        return result
    except Exception as e:
        logger.error(f"Telegram分析失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Telegram分析失败: {str(e)}"
        )


@router.get("/trends/{keyword}")
async def get_trend_score(
    keyword: str,
    timeframe: str = Query("7d", description="时间范围")
):
    """获取Google Trends趋势评分"""
    try:
        result = await sentiment_analyzer.google_trends.get_trend_score(keyword, timeframe)
        return result
    except Exception as e:
        logger.error(f"Google Trends分析失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Google Trends分析失败: {str(e)}"
        )





