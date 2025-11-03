"""
Solana DEX客户端
支持Orca、Raydium、Jupiter等
"""
import httpx
from typing import Dict, Optional, Any, List
from utils.logger import logger
from config import get_settings


class OrcaClient:
    """Orca DEX客户端"""
    
    def __init__(self):
        self.base_url = "https://api.orca.so"
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def get_quote(
        self,
        token_in: str,
        token_out: str,
        amount: int
    ) -> Optional[Dict[str, Any]]:
        """获取交易报价"""
        try:
            # Orca API端点
            url = f"{self.base_url}/v1/quote"
            params = {
                "inputMint": token_in,
                "outputMint": token_out,
                "amount": str(amount),
                "slippageBps": 50  # 0.5%滑点
            }
            
            async with self.client as client:
                response = await client.get(url, params=params)
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "provider": "orca",
                        "input_amount": amount,
                        "output_amount": data.get("outAmount", "0"),
                        "price_impact": data.get("priceImpact", 0),
                        "route": data.get("route", [])
                    }
            return None
        except Exception as e:
            logger.error(f"Orca报价失败: {e}")
            return None


class RaydiumClient:
    """Raydium DEX客户端"""
    
    def __init__(self):
        self.base_url = "https://api.raydium.io"
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def get_quote(
        self,
        token_in: str,
        token_out: str,
        amount: int
    ) -> Optional[Dict[str, Any]]:
        """获取交易报价"""
        try:
            # Raydium API端点
            url = f"{self.base_url}/v2/ammV3/route"
            payload = {
                "inputMint": token_in,
                "outputMint": token_out,
                "amount": str(amount),
                "otherAmountThreshold": "0",
                "slippageBps": 50,
                "swapMode": "ExactIn"
            }
            
            async with self.client as client:
                response = await client.post(url, json=payload)
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "provider": "raydium",
                        "input_amount": amount,
                        "output_amount": data.get("otherAmountThreshold", "0"),
                        "price_impact": 0,
                        "route": data.get("route", [])
                    }
            return None
        except Exception as e:
            logger.error(f"Raydium报价失败: {e}")
            return None


class JupiterClient:
    """Jupiter聚合器客户端"""
    
    def __init__(self):
        self.base_url = "https://quote-api.jup.ag/v6"
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def get_quote(
        self,
        token_in: str,
        token_out: str,
        amount: int,
        slippage: float = 0.5
    ) -> Optional[Dict[str, Any]]:
        """获取交易报价（Jupiter聚合多个DEX）"""
        try:
            url = f"{self.base_url}/quote"
            params = {
                "inputMint": token_in,
                "outputMint": token_out,
                "amount": str(amount),
                "slippageBps": int(slippage * 100)
            }
            
            async with self.client as client:
                response = await client.get(url, params=params)
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "provider": "jupiter",
                        "input_amount": amount,
                        "output_amount": data.get("outAmount", "0"),
                        "price_impact_pct": data.get("priceImpactPct", 0),
                        "route_plan": data.get("routePlan", []),
                        "platform_fee": data.get("platformFee", {})
                    }
            return None
        except Exception as e:
            logger.error(f"Jupiter报价失败: {e}")
            return None
    
    async def get_best_quote(
        self,
        token_in: str,
        token_out: str,
        amount: int
    ) -> Optional[Dict[str, Any]]:
        """获取最优报价（Jupiter会自动聚合）"""
        return await self.get_quote(token_in, token_out, amount)


class SolanaDEXAggregator:
    """Solana DEX聚合器"""
    
    def __init__(self):
        self.orca = OrcaClient()
        self.raydium = RaydiumClient()
        self.jupiter = JupiterClient()
    
    async def get_best_quote(
        self,
        token_in: str,
        token_out: str,
        amount: int
    ) -> Optional[Dict[str, Any]]:
        """获取最优报价（比较所有DEX）"""
        # 优先使用Jupiter（它是聚合器，已经比较了多个DEX）
        jupiter_quote = await self.jupiter.get_best_quote(token_in, token_out, amount)
        if jupiter_quote:
            return jupiter_quote
        
        # 如果Jupiter失败，比较Orca和Raydium
        quotes = []
        
        orca_quote = await self.orca.get_quote(token_in, token_out, amount)
        if orca_quote:
            quotes.append(orca_quote)
        
        raydium_quote = await self.raydium.get_quote(token_in, token_out, amount)
        if raydium_quote:
            quotes.append(raydium_quote)
        
        if not quotes:
            return None
        
        # 选择输出金额最大的
        best = max(quotes, key=lambda q: int(q.get("output_amount", "0")))
        best["all_quotes"] = quotes
        
        return best





