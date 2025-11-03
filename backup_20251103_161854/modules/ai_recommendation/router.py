
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from utils.logger import logger
from .ai_engine import AIEngine
from ..data_transparency.transparency_engine import TransparencyEngine
from .models import (
    TokenRecommendation, TechnicalAnalysis, ContractSecurityScore,
    MarketSentiment, RecommendationRequest, RecommendationResponse,
    AccuracyMetrics, ModelPerformance
)

router = APIRouter()
ai_engine = AIEngine()
transparency_engine = TransparencyEngine()

@router.post("/get-recommendations", response_model=RecommendationResponse)
async def get_token_recommendations(request: RecommendationRequest):
    """获取代币推荐（自动创建数据透明记录）"""
    try:
        recommendations = ai_engine.get_recommendations(request)
        
        # 为每个推荐创建透明记录
        for rec in recommendations.recommendations:
            try:
                # 获取详细分析数据
                technical = ai_engine.get_technical_analysis(rec.token_address, rec.chain.value)
                security = ai_engine.get_contract_security_score(rec.token_address, rec.chain.value)
                sentiment = ai_engine.get_market_sentiment(rec.token_address, rec.chain.value)
                
                # 创建透明记录
                transparency_engine.create_recommendation_record(
                    token_address=rec.token_address,
                    chain=rec.chain.value,
                    recommendation_type=rec.recommendation_type.value,
                    score=rec.score,
                    reasoning=rec.reasoning,
                    technical_indicators={
                        "rsi": technical.rsi if technical.rsi else None,
                        "macd": technical.macd if technical.macd else None,
                        "bollinger": technical.bollinger_bands if technical.bollinger_bands else None,
                        "score": technical.overall_score if technical.overall_score else 0
                    },
                    contract_analysis={
                        "security_score": security.overall_score,
                        "risk_level": security.risk_level.value,
                        "issues": [issue.description for issue in (security.issues or [])]
                    },
                    market_sentiment={
                        "sentiment_score": sentiment.overall_score,
                        "sources": {src.name: src.score for src in (sentiment.sources or [])}
                    },
                    predicted_price=rec.predicted_price,
                    target_price=rec.target_price,
                    stop_loss=rec.stop_loss,
                    take_profit=rec.take_profit
                )
                logger.info(f"为推荐创建透明记录: {rec.token_address}")
            except Exception as e:
                logger.warning(f"创建透明记录失败: {e}, 但推荐仍会返回")
        
        return recommendations
    except Exception as e:
        logger.error(f"获取代币推荐失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取代币推荐失败: {str(e)}"
        )

@router.get("/technical-analysis/{token_address}", response_model=TechnicalAnalysis)
async def get_technical_analysis(token_address: str, chain: str = "ethereum"):
    """获取代币技术面分析"""
    try:
        analysis = ai_engine.get_technical_analysis(token_address, chain)
        return analysis
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"获取技术面分析失败: {str(e)}"
        )

@router.get("/security-score/{token_address}", response_model=ContractSecurityScore)
async def get_contract_security_score(token_address: str, chain: str = "ethereum"):
    """获取合约安全评分"""
    try:
        security_score = ai_engine.get_contract_security_score(token_address, chain)
        return security_score
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"获取合约安全评分失败: {str(e)}"
        )

@router.get("/market-sentiment/{token_address}", response_model=MarketSentiment)
async def get_market_sentiment(token_address: str, chain: str = "ethereum"):
    """获取市场热度分析"""
    try:
        sentiment = ai_engine.get_market_sentiment(token_address, chain)
        return sentiment
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"获取市场热度分析失败: {str(e)}"
        )

@router.get("/accuracy-metrics", response_model=List[AccuracyMetrics])
async def get_accuracy_metrics(timeframe: str = "30d"):
    """获取推荐准确度指标"""
    try:
        metrics = ai_engine.get_accuracy_metrics(timeframe)
        return metrics
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取准确度指标失败: {str(e)}"
        )

@router.get("/model-performance", response_model=List[ModelPerformance])
async def get_model_performance():
    """获取模型性能指标"""
    try:
        performance = ai_engine.get_model_performance()
        return performance
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取模型性能指标失败: {str(e)}"
        )

@router.post("/feedback")
async def submit_recommendation_feedback(
    token_address: str,
    recommendation_id: str,
    was_accurate: bool,
    actual_price_change: float,
    timeframe: str
):
    """提交推荐反馈"""
    try:
        result = ai_engine.submit_feedback(
            token_address=token_address,
            recommendation_id=recommendation_id,
            was_accurate=was_accurate,
            actual_price_change=actual_price_change,
            timeframe=timeframe
        )
        return {"status": "success", "result": result}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"提交反馈失败: {str(e)}"
        )
