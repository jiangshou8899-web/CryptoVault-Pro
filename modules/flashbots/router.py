"""
Flashbots API路由
"""
from fastapi import APIRouter, HTTPException, status, Body
from typing import Dict, Any, List
from utils.logger import logger
from .flashbots_client import FlashbotsClient

router = APIRouter()
flashbots_client = FlashbotsClient()


@router.post("/send-bundle")
async def send_bundle(
    transactions: List[Dict[str, Any]] = Body(..., description="交易列表"),
    target_block: int = Body(..., description="目标区块号")
):
    """发送交易包到Flashbots（防止抢跑）"""
    try:
        result = await flashbots_client.send_bundle(transactions, target_block)
        return result
    except Exception as e:
        logger.error(f"发送交易包失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"发送交易包失败: {str(e)}"
        )


@router.post("/protect-transaction")
async def protect_transaction(
    swap_transaction: Dict[str, Any] = Body(..., description="原始交换交易"),
    protection_type: str = Body("anti_mev", description="保护类型")
):
    """构建受保护交易（防止MEV攻击）"""
    try:
        protected = flashbots_client.build_protected_transaction(
            swap_transaction,
            protection_type
        )
        return protected
    except Exception as e:
        logger.error(f"构建受保护交易失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"构建受保护交易失败: {str(e)}"
        )


@router.get("/bundle-status/{bundle_hash}")
async def get_bundle_status(bundle_hash: str):
    """查询交易包状态"""
    try:
        status_info = await flashbots_client.get_bundle_status(bundle_hash)
        return status_info
    except Exception as e:
        logger.error(f"查询交易包状态失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"查询交易包状态失败: {str(e)}"
        )





