
from fastapi import APIRouter, Depends, HTTPException, status, Query, Path
from typing import List, Optional
from pydantic import BaseModel, Field, validator
from utils.logger import logger
from .wallet_manager import WalletManager
from .models import Wallet, WalletCreate, WalletImport, Transaction

router = APIRouter()
wallet_manager = WalletManager()

@router.post("/create", response_model=Wallet)
async def create_wallet(wallet_data: WalletCreate):
    """创建新的冷钱包"""
    try:
        logger.info(f"创建钱包请求: name={wallet_data.name}, chains={[c.value for c in wallet_data.chains]}")
        wallet = wallet_manager.create_wallet(
            name=wallet_data.name,
            password=wallet_data.password,
            chains=wallet_data.chains
        )
        logger.info(f"钱包创建成功: wallet_id={wallet.id}")
        return wallet
    except ValueError as e:
        logger.warning(f"创建钱包失败（参数错误）: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"创建钱包失败: {str(e)}"
        )
    except Exception as e:
        logger.error(f"创建钱包失败（未知错误）: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="创建钱包时发生内部错误"
        )

@router.post("/import", response_model=Wallet)
async def import_wallet(wallet_data: WalletImport):
    """导入现有钱包"""
    try:
        wallet = wallet_manager.import_wallet(
            name=wallet_data.name,
            private_key=wallet_data.private_key,
            password=wallet_data.password,
            chains=wallet_data.chains
        )
        return wallet
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"导入钱包失败: {str(e)}"
        )

@router.get("/list", response_model=List[Wallet])
async def list_wallets():
    """获取所有钱包列表"""
    try:
        wallets = wallet_manager.list_wallets()
        return wallets
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取钱包列表失败: {str(e)}"
        )

@router.get("/{wallet_id}/balance")
async def get_wallet_balance(
    wallet_id: str = Path(..., description="钱包ID"),
    chain: Optional[str] = Query(None, description="链名称（可选）")
):
    """获取钱包余额（带区块浏览器校验）"""
    try:
        logger.debug(f"获取钱包余额: wallet_id={wallet_id}, chain={chain}")
        balance = await wallet_manager.get_balance(wallet_id, chain)
        return {"wallet_id": wallet_id, "chain": chain, "balance": balance}
    except ValueError as e:
        logger.warning(f"获取钱包余额失败（参数错误）: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except FileNotFoundError:
        logger.warning(f"钱包不存在: wallet_id={wallet_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"钱包不存在: {wallet_id}"
        )
    except Exception as e:
        logger.error(f"获取钱包余额失败（未知错误）: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取钱包余额时发生内部错误"
        )

@router.get("/{wallet_id}/transactions", response_model=List[Transaction])
async def get_wallet_transactions(
    wallet_id: str = Path(..., description="钱包ID"),
    chain: Optional[str] = Query(None, description="链名称（可选）"),
    limit: int = Query(50, ge=1, le=1000, description="返回交易数量限制（1-1000）")
):
    """获取钱包交易历史"""
    try:
        logger.debug(f"获取交易历史: wallet_id={wallet_id}, chain={chain}, limit={limit}")
        transactions = wallet_manager.get_transactions(wallet_id, chain, limit)
        return transactions
    except ValueError as e:
        logger.warning(f"获取交易历史失败（参数错误）: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except FileNotFoundError:
        logger.warning(f"钱包不存在: wallet_id={wallet_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"钱包不存在: {wallet_id}"
        )
    except Exception as e:
        logger.error(f"获取交易历史失败（未知错误）: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取交易历史时发生内部错误"
        )

@router.post("/{wallet_id}/aggregate-addresses")
async def aggregate_wallet_addresses(wallet_id: str):
    """聚合钱包地址"""
    try:
        addresses = wallet_manager.aggregate_addresses(wallet_id)
        return {"wallet_id": wallet_id, "addresses": addresses}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"聚合地址失败: {str(e)}"
        )

@router.post("/generate-vanity-address")
async def generate_vanity_address(
    chain: str,
    prefix: Optional[str] = None,
    suffix: Optional[str] = None,
    max_attempts: int = 1000000
):
    """生成靓号地址（支持前缀/后缀定制）"""
    try:
        from .vanity_address import VanityAddressGenerator
        
        generator = VanityAddressGenerator()
        
        if chain.lower() == "solana":
            public_key, secret_key = generator.generate_solana_vanity(
                prefix=prefix,
                suffix=suffix,
                max_attempts=max_attempts
            )
            return {
                "chain": "solana",
                "address": public_key,
                "secret_key": secret_key.hex(),
                "prefix": prefix,
                "suffix": suffix,
                "warning": "请妥善保管私钥，丢失将无法找回"
            }
        elif chain.lower() in ["ethereum", "bsc", "polygon", "arbitrum", "avalanche"]:
            address, private_key = generator.generate_ethereum_vanity(
                prefix=prefix,
                suffix=suffix,
                max_attempts=max_attempts
            )
            return {
                "chain": chain.lower(),
                "address": address,
                "private_key": private_key,
                "prefix": prefix,
                "suffix": suffix,
                "warning": "请妥善保管私钥，丢失将无法找回"
            }
        else:
            raise ValueError(f"不支持的链类型: {chain}")
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"生成靓号地址失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="生成靓号地址时发生内部错误"
        )

@router.get("/estimate-vanity-time")
async def estimate_vanity_generation_time(
    chain: str,
    prefix_length: int,
    suffix_length: int
):
    """估算靓号地址生成时间"""
    try:
        from .vanity_address import VanityAddressGenerator
        
        generator = VanityAddressGenerator()
        estimation = generator.estimate_generation_time(
            prefix_length=prefix_length,
            suffix_length=suffix_length,
            chain=chain.lower()
        )
        return estimation
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
