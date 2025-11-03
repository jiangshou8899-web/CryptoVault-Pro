"""
Solana DEX API路由
"""
from fastapi import APIRouter, HTTPException, status, Query
from typing import Dict, Any, Optional
from utils.logger import logger
from .solana_dex_client import SolanaDEXAggregator

router = APIRouter()
dex_aggregator = SolanaDEXAggregator()


@router.get("/quote")
async def get_solana_quote(
    token_in: str = Query(..., description="输入代币地址"),
    token_out: str = Query(..., description="输出代币地址"),
    amount: int = Query(..., description="输入金额（最小单位）"),
    provider: Optional[str] = Query(None, description="指定DEX（orca/raydium/jupiter）")
):
    """获取Solana DEX交易报价"""
    try:
        if provider:
            if provider.lower() == "orca":
                quote = await dex_aggregator.orca.get_quote(token_in, token_out, amount)
            elif provider.lower() == "raydium":
                quote = await dex_aggregator.raydium.get_quote(token_in, token_out, amount)
            elif provider.lower() == "jupiter":
                quote = await dex_aggregator.jupiter.get_quote(token_in, token_out, amount)
            else:
                raise ValueError(f"不支持的DEX: {provider}")
        else:
            quote = await dex_aggregator.get_best_quote(token_in, token_out, amount)
        
        if not quote:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="无法获取报价"
            )
        
        return quote
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"获取Solana报价失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取报价失败: {str(e)}"
        )


@router.get("/supported-dexes")
async def get_supported_dexes():
    """获取支持的Solana DEX列表"""
    return {
        "dexes": [
            {
                "name": "Orca",
                "id": "orca",
                "description": "Solana生态最大的AMM DEX",
                "website": "https://www.orca.so"
            },
            {
                "name": "Raydium",
                "id": "raydium",
                "description": "Solana生态流动性协议和AMM",
                "website": "https://raydium.io"
            },
            {
                "name": "Jupiter",
                "id": "jupiter",
                "description": "Solana DEX聚合器，自动寻找最优路径",
                "website": "https://jup.ag"
            }
        ]
    }





