"""
DEX聚合器服务模块
聚合多个去中心化交易所，提供最优交易路径
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, List, Optional
import asyncio
import aiohttp
from datetime import datetime

router = APIRouter()

# 尝试导入数据透明度服务
try:
    from modules.data_transparency.service import transparency_service
    DATA_TRANSPARENCY_AVAILABLE = True
except ImportError:
    DATA_TRANSPARENCY_AVAILABLE = False
    transparency_service = None

class DEXAggregatorService:
    """DEX聚合器服务"""
    
    def __init__(self):
        self.supported_chains = {
            "ethereum": "https://api.1inch.io/v5.0/1",
            "bsc": "https://api.1inch.io/v5.0/56",
            "polygon": "https://api.1inch.io/v5.0/137"
        }
        self.session = None
    
    async def initialize(self):
        """初始化HTTP会话"""
        if not self.session:
            self.session = aiohttp.ClientSession()
    
    async def close(self):
        """关闭HTTP会话"""
        if self.session:
            await self.session.close()
            self.session = None
    
    async def get_quote(self, chain: str, from_token: str, to_token: str, amount: str) -> Dict:
        """获取交易报价"""
        if chain not in self.supported_chains:
            raise ValueError(f"不支持的链: {chain}")
        
        if not self.session:
            await self.initialize()
        
        url = f"{self.supported_chains[chain]}/quote"
        params = {
            "fromTokenAddress": from_token,
            "toTokenAddress": to_token,
            "amount": amount
        }
        
        try:
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    # 记录数据流
                    if DATA_TRANSPARENCY_AVAILABLE and transparency_service:
                        transparency_service.register_data_flow(
                            "dex_aggregator", "1inch_api", "quote_request",
                            {
                                "chain": chain,
                                "from_token": from_token[:10] + "...",
                                "to_token": to_token[:10] + "...",
                                "amount": amount
                            }
                        )
                        # 记录模块交互
                        transparency_service.register_module_interaction(
                            "dex_aggregator", "ai_recommendation", "price_data"
                        )
                    
                    return {
                        "status": "success",
                        "data": data,
                        "timestamp": datetime.now().isoformat()
                    }
                else:
                    error_text = await response.text()
                    raise Exception(f"API请求失败: {response.status} - {error_text}")
        except Exception as e:
            raise Exception(f"获取报价失败: {str(e)}")
    
    async def get_swap_data(self, chain: str, from_token: str, to_token: str, amount: str, 
                           from_address: str, slippage: int = 1) -> Dict:
        """获取交换交易数据"""
        if chain not in self.supported_chains:
            raise ValueError(f"不支持的链: {chain}")
        
        if not self.session:
            await self.initialize()
        
        url = f"{self.supported_chains[chain]}/swap"
        params = {
            "fromTokenAddress": from_token,
            "toTokenAddress": to_token,
            "amount": amount,
            "fromAddress": from_address,
            "slippage": slippage
        }
        
        try:
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    # 记录数据流
                    if DATA_TRANSPARENCY_AVAILABLE and transparency_service:
                        transparency_service.register_data_flow(
                            "dex_aggregator", "1inch_api", "swap_data_request",
                            {
                                "chain": chain,
                                "from_token": from_token[:10] + "...",
                                "to_token": to_token[:10] + "...",
                                "amount": amount,
                                "from_address": from_address[:10] + "..."
                            }
                        )
                        # 记录模块交互
                        transparency_service.register_module_interaction(
                            "dex_aggregator", "cold_wallet", "transaction_data"
                        )
                    
                    return {
                        "status": "success",
                        "data": data,
                        "timestamp": datetime.now().isoformat()
                    }
                else:
                    error_text = await response.text()
                    raise Exception(f"API请求失败: {response.status} - {error_text}")
        except Exception as e:
            raise Exception(f"获取交换数据失败: {str(e)}")

# 创建全局服务实例
dex_service = DEXAggregatorService()

@router.get("/")
async def get_module_info():
    """获取模块信息"""
    return {
        "module": "dex_aggregator",
        "version": "1.0.0",
        "description": "DEX聚合器模块，聚合多个去中心化交易所，提供最优交易路径",
        "supported_chains": list(dex_service.supported_chains.keys()),
        "status": "active"
    }

@router.get("/quote/{chain}")
async def get_quote(chain: str, from_token: str, to_token: str, amount: str):
    """获取交易报价"""
    try:
        result = await dex_service.get_quote(chain, from_token, to_token, amount)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/swap-data/{chain}")
async def get_swap_data(chain: str, from_token: str, to_token: str, amount: str, 
                       from_address: str, slippage: int = 1):
    """获取交换交易数据"""
    try:
        result = await dex_service.get_swap_data(chain, from_token, to_token, amount, 
                                               from_address, slippage)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 在应用关闭时清理资源
@router.on_event("shutdown")
async def shutdown_event():
    """应用关闭事件"""
    await dex_service.close()