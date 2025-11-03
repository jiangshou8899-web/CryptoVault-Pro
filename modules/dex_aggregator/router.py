
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from .dex_aggregator import DexAggregator
from .models import (
    SwapRequest, SwapResponse, LiquidityPool, 
    DexInfo, Route, SlippageCalculation, GasEstimate
)

router = APIRouter()
dex_aggregator = DexAggregator()

@router.get("/supported-dexes", response_model=List[DexInfo])
async def get_supported_dexes(chain: Optional[str] = None):
    """获取支持的DEX列表"""
    try:
        dexes = dex_aggregator.get_supported_dexes(chain)
        return dexes
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取支持的DEX列表失败: {str(e)}"
        )

@router.get("/liquidity-pools", response_model=List[LiquidityPool])
async def get_liquidity_pools(
    chain: str, 
    token_a: Optional[str] = None, 
    token_b: Optional[str] = None,
    limit: int = 50
):
    """获取流动性池信息"""
    try:
        pools = dex_aggregator.get_liquidity_pools(chain, token_a, token_b, limit)
        return pools
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取流动性池信息失败: {str(e)}"
        )

@router.post("/quote", response_model=SwapResponse)
async def get_swap_quote(request: SwapRequest):
    """获取交易报价"""
    try:
        quote = dex_aggregator.get_swap_quote(request)
        return quote
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"获取交易报价失败: {str(e)}"
        )

@router.post("/execute-swap", response_model=Dict[str, Any])
async def execute_swap(request: SwapRequest):
    """执行交易"""
    try:
        result = dex_aggregator.execute_swap(request)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"执行交易失败: {str(e)}"
        )

@router.get("/routes", response_model=List[Route])
async def get_optimal_routes(
    chain: str,
    token_in: str,
    token_out: str,
    amount_in: str,
    dexes: Optional[List[str]] = None
):
    """获取最优交易路径"""
    try:
        routes = dex_aggregator.get_optimal_routes(
            chain=chain,
            token_in=token_in,
            token_out=token_out,
            amount_in=amount_in,
            dexes=dexes
        )
        return routes
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"获取最优交易路径失败: {str(e)}"
        )

@router.post("/calculate-slippage", response_model=SlippageCalculation)
async def calculate_slippage(request: SwapRequest):
    """计算交易滑点"""
    try:
        slippage = dex_aggregator.calculate_slippage(request)
        return slippage
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"计算滑点失败: {str(e)}"
        )

@router.post("/estimate-gas", response_model=GasEstimate)
async def estimate_gas(request: SwapRequest):
    """估算Gas费用"""
    try:
        gas_estimate = dex_aggregator.estimate_gas(request)
        return gas_estimate
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"估算Gas费用失败: {str(e)}"
        )

@router.post("/cross-chain-swap", response_model=Dict[str, Any])
async def cross_chain_swap(
    chain_from: str,
    chain_to: str,
    token_in: str,
    token_out: str,
    amount_in: str,
    slippage: float = 1.0
):
    """执行跨链交易"""
    try:
        result = dex_aggregator.cross_chain_swap(
            chain_from=chain_from,
            chain_to=chain_to,
            token_in=token_in,
            token_out=token_out,
            amount_in=amount_in,
            slippage=slippage
        )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"执行跨链交易失败: {str(e)}"
        )
