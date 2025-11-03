"""
数据透明度API路由
"""
from fastapi import APIRouter, HTTPException, status, Query, Path
from typing import List, Optional
from utils.logger import logger
from .transparency_engine import TransparencyEngine

router = APIRouter()
transparency_engine = TransparencyEngine()


@router.get("/recommendation/{recommendation_id}")
async def get_recommendation_details(recommendation_id: str = Path(..., description="推荐ID")):
    """获取推荐详细信息（包含完整数据溯源）"""
    try:
        details = transparency_engine.get_recommendation_details(recommendation_id)
        return details
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"获取推荐详情失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取推荐详情时发生内部错误"
        )


@router.get("/leaderboard")
async def get_accuracy_leaderboard(
    timeframe: str = Query("30d", description="时间范围 (1h, 24h, 7d, 30d)"),
    limit: int = Query(20, ge=1, le=100, description="返回数量限制")
):
    """获取推荐准确度排行榜"""
    try:
        leaderboard = transparency_engine.get_recommendation_leaderboard(timeframe, limit)
        return {
            "timeframe": timeframe,
            "total": len(leaderboard),
            "leaderboard": leaderboard
        }
    except Exception as e:
        logger.error(f"获取排行榜失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取排行榜时发生内部错误"
        )


@router.post("/verify/{recommendation_id}")
async def verify_recommendation(
    recommendation_id: str = Path(..., description="推荐ID"),
    current_price: float = Query(..., description="当前价格"),
    timeframes: Optional[List[str]] = Query(None, description="验证时间范围列表")
):
    """验证推荐准确度"""
    try:
        if timeframes is None:
            timeframes = ["1h", "24h", "7d", "30d"]
        
        accuracy = transparency_engine.verify_recommendation_accuracy(
            recommendation_id,
            current_price,
            timeframes
        )
        
        return {
            "recommendation_id": recommendation_id,
            "accuracy_score": accuracy.accuracy_score,
            "predicted_outcome": accuracy.predicted_outcome,
            "actual_outcome": accuracy.actual_outcome,
            "verification_status": accuracy.verification_status.value,
            "timeframes": {
                tf: {
                    "price_change_percent": comp.price_change_percent,
                    "status": comp.status,
                    "time_elapsed_hours": comp.time_elapsed_hours
                }
                for tf, comp in accuracy.timeframes.items()
            }
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"验证推荐失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="验证推荐时发生内部错误"
        )


@router.get("/statistics")
async def get_transparency_statistics():
    """获取数据透明度统计信息"""
    try:
        total_recommendations = len(transparency_engine.recommendations_db)
        verified_count = len(transparency_engine.accuracy_tracking)
        
        if verified_count > 0:
            avg_accuracy = sum(
                acc.accuracy_score 
                for acc in transparency_engine.accuracy_tracking.values()
            ) / verified_count
        else:
            avg_accuracy = 0
        
        return {
            "total_recommendations": total_recommendations,
            "verified_recommendations": verified_count,
            "average_accuracy_score": round(avg_accuracy, 2),
            "verification_rate": round((verified_count / total_recommendations * 100) if total_recommendations > 0 else 0, 2)
        }
    except Exception as e:
        logger.error(f"获取统计信息失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取统计信息时发生内部错误"
        )





