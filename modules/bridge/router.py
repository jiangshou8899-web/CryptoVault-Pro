"""
跨链桥API路由
"""
from fastapi import APIRouter, HTTPException, status, Query
from typing import Dict, Any, Optional
from utils.logger import logger
from .bridge_client import CrossChainBridge

router = APIRouter()
bridge_client = CrossChainBridge()


@router.get("/quote")
async def get_bridge_quote(
    chain_from: str = Query(..., description="源链"),
    chain_to: str = Query(..., description="目标链"),
    token: str = Query(..., description="代币地址"),
    amount: str = Query(..., description="转账金额")
):
    """获取跨链转账报价"""
    try:
        quote = await bridge_client.get_best_route(chain_from, chain_to, token, amount)
        if not quote:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="无法找到跨链路由"
            )
        return quote
    except Exception as e:
        logger.error(f"获取跨链报价失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取跨链报价失败: {str(e)}"
        )


@router.post("/execute")
async def execute_bridge(
    chain_from: str = Query(..., description="源链"),
    chain_to: str = Query(..., description="目标链"),
    token: str = Query(..., description="代币地址"),
    amount: str = Query(..., description="转账金额"),
    recipient: str = Query(..., description="接收地址"),
    provider: Optional[str] = Query(None, description="指定桥（stargate/axelar）")
):
    """执行跨链转账"""
    try:
        result = await bridge_client.execute_bridge(
            chain_from=chain_from,
            chain_to=chain_to,
            token=token,
            amount=amount,
            recipient=recipient,
            provider=provider
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"执行跨链转账失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"执行跨链转账失败: {str(e)}"
        )


@router.get("/supported-bridges")
async def get_supported_bridges():
    """获取支持的跨链桥列表"""
    return {
        "bridges": [
            {
                "name": "Stargate",
                "id": "stargate",
                "description": "全链流动性传输协议",
                "website": "https://stargate.finance",
                "supported_chains": ["ethereum", "bsc", "polygon", "arbitrum", "avalanche", "optimism"]
            },
            {
                "name": "Axelar",
                "id": "axelar",
                "description": "去中心化跨链通信网络",
                "website": "https://axelar.network",
                "supported_chains": ["ethereum", "polygon", "avalanche", "moonbeam"]
            }
        ]
    }





