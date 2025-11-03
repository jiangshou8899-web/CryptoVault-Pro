"""
新币狙击API路由
"""
from fastapi import APIRouter, HTTPException, status, Query, Path
from typing import List, Optional, Dict, Any
from utils.logger import logger
from .sniper_engine import SniperEngine
from .models import (
    SniperRequest, SniperResponse, SniperStatistics,
    TokenEvent, HoneypotDetection, RiskAssessment,
    ChainType
)

router = APIRouter()
sniper_engine = SniperEngine()


@router.get("/events", response_model=List[TokenEvent])
async def get_recent_events(
    chain: str = Query("ethereum", description="链名称"),
    limit: int = Query(50, ge=1, le=100, description="返回数量限制")
):
    """获取最近的代币事件"""
    try:
        events = await sniper_engine.get_recent_events(chain, limit)
        return events
    except Exception as e:
        logger.error(f"获取代币事件失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取代币事件失败: {str(e)}"
        )


@router.post("/check-honeypot", response_model=HoneypotDetection)
async def check_honeypot(
    token_address: str = Query(..., description="代币地址"),
    chain: str = Query("ethereum", description="链名称")
):
    """检查代币是否为蜜罐"""
    try:
        detection = await sniper_engine.check_honeypot(token_address, chain)
        return detection
    except Exception as e:
        logger.error(f"蜜罐检测失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"蜜罐检测失败: {str(e)}"
        )


@router.post("/assess-risk", response_model=RiskAssessment)
async def assess_token_risk(
    token_address: str = Query(..., description="代币地址"),
    chain: str = Query("ethereum", description="链名称")
):
    """评估代币风险"""
    try:
        assessment = await sniper_engine.assess_token_risk(token_address, chain)
        return assessment
    except Exception as e:
        logger.error(f"风险评估失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"风险评估失败: {str(e)}"
        )


@router.post("/execute", response_model=SniperResponse)
async def execute_snipe(request: SniperRequest):
    """执行新币狙击"""
    try:
        logger.info(f"执行狙击: {request.token_address} on {request.chain.value}")
        response = await sniper_engine.execute_snipe(request)
        return response
    except Exception as e:
        logger.error(f"执行狙击失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"执行狙击失败: {str(e)}"
        )


@router.get("/statistics", response_model=SniperStatistics)
async def get_sniper_statistics(
    timeframe: str = Query("7d", description="时间范围")
):
    """获取狙击统计数据"""
    try:
        stats = await sniper_engine.get_sniper_statistics(timeframe)
        return stats
    except Exception as e:
        logger.error(f"获取统计数据失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取统计数据失败: {str(e)}"
        )





