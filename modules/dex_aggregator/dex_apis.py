"""
DEX聚合API客户端
对接1inch、Paraswap等聚合器
"""
import httpx
from typing import Dict, Optional, Any, List
from utils.logger import logger
from config import get_settings


class OneInchAPI:
    """1inch API客户端"""
    
    def __init__(self):
        self.base_url = "https://api.1inch.dev"
        self.api_key = ""  # 需要配置1inch API key
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def get_quote(
        self,
        chain_id: int,
        from_token: str,
        to_token: str,
        amount: str,
        decimals: int = 18
    ) -> Optional[Dict[str, Any]]:
        """获取交易报价"""
        url = f"{self.base_url}/swap/v6.0/{chain_id}/quote"
        
        params = {
            "src": from_token,
            "dst": to_token,
            "amount": amount,
            "from": decimals,
            "slippage": "1"
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "application/json"
        }
        
        try:
            async with self.client as client:
                response = await client.get(url, params=params, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "provider": "1inch",
                        "from_token": from_token,
                        "to_token": to_token,
                        "amount_in": amount,
                        "amount_out": data.get("dstAmount", "0"),
                        "gas_estimate": data.get("estimatedGas", "0"),
                        "price": data.get("protocols", []),
                        "slippage": float(data.get("slippage", "0")) / 100
                    }
                else:
                    logger.warning(f"1inch API错误: {response.status_code}")
                    return None
        except Exception as e:
            logger.error(f"1inch API调用失败: {e}")
            return None
    
    async def get_routes(
        self,
        chain_id: int,
        from_token: str,
        to_token: str,
        amount: str
    ) -> Optional[List[Dict[str, Any]]]:
        """获取所有可能的路由"""
        # 简化实现，实际应该调用1inch的路由API
        quote = await self.get_quote(chain_id, from_token, to_token, amount)
        if quote:
            return [quote]
        return []


class ParaswapAPI:
    """Paraswap API客户端"""
    
    def __init__(self):
        self.base_url = "https://apiv5.paraswap.io"
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def get_quote(
        self,
        chain_id: int,
        from_token: str,
        to_token: str,
        amount: str,
        user_address: str
    ) -> Optional[Dict[str, Any]]:
        """获取交易报价"""
        url = f"{self.base_url}/prices"
        
        params = {
            "srcToken": from_token,
            "destToken": to_token,
            "amount": amount,
            "srcDecimals": 18,
            "destDecimals": 18,
            "side": "SELL",
            "network": chain_id,
            "userAddress": user_address
        }
        
        try:
            async with self.client as client:
                response = await client.get(url, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    return {
                        "provider": "paraswap",
                        "from_token": from_token,
                        "to_token": to_token,
                        "amount_in": amount,
                        "amount_out": data.get("priceRoute", {}).get("destAmount", "0"),
                        "gas_estimate": data.get("priceRoute", {}).get("gasCost", "0"),
                        "price": data.get("priceRoute", {}).get("bestRoute", []),
                        "slippage": 0
                    }
                else:
                    logger.warning(f"Paraswap API错误: {response.status_code}")
                    return None
        except Exception as e:
            logger.error(f"Paraswap API调用失败: {e}")
            return None
    
    async def build_transaction(
        self,
        chain_id: int,
        from_token: str,
        to_token: str,
        amount: str,
        user_address: str,
        slippage: float = 1.0
    ) -> Optional[Dict[str, Any]]:
        """构建交易"""
        url = f"{self.base_url}/transactions/{chain_id}"
        
        quote = await self.get_quote(chain_id, from_token, to_token, amount, user_address)
        if not quote:
            return None
        
        payload = {
            "srcToken": from_token,
            "destToken": to_token,
            "srcAmount": amount,
            "destAmount": quote["amount_out"],
            "userAddress": user_address,
            "slippage": int(slippage * 100),
            "deadline": None,
            "priceRoute": quote.get("price", {})
        }
        
        try:
            async with self.client as client:
                response = await client.post(url, json=payload)
                
                if response.status_code == 200:
                    return response.json()
                return None
        except Exception as e:
            logger.error(f"Paraswap构建交易失败: {e}")
            return None


class DEXAggregatorClient:
    """DEX聚合器统一客户端"""
    
    def __init__(self):
        self.oneinch = OneInchAPI()
        self.paraswap = ParaswapAPI()
        self.chain_ids = {
            "ethereum": 1,
            "bsc": 56,
            "polygon": 137,
            "arbitrum": 42161,
            "avalanche": 43114
        }
    
    async def get_best_quote(
        self,
        chain: str,
        from_token: str,
        to_token: str,
        amount: str,
        user_address: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """获取最优报价（比较多个聚合器）"""
        chain_id = self.chain_ids.get(chain.lower())
        if not chain_id:
            logger.error(f"不支持的链: {chain}")
            return None
        
        # 并行获取所有聚合器的报价
        quotes = []
        
        # 1inch报价
        try:
            oneinch_quote = await self.oneinch.get_quote(
                chain_id, from_token, to_token, amount
            )
            if oneinch_quote:
                quotes.append(oneinch_quote)
        except Exception as e:
            logger.warning(f"1inch报价失败: {e}")
        
        # Paraswap报价
        if user_address:
            try:
                paraswap_quote = await self.paraswap.get_quote(
                    chain_id, from_token, to_token, amount, user_address
                )
                if paraswap_quote:
                    quotes.append(paraswap_quote)
            except Exception as e:
                logger.warning(f"Paraswap报价失败: {e}")
        
        if not quotes:
            return None
        
        # 选择最优报价（输出金额最大）
        best_quote = max(quotes, key=lambda q: int(q.get("amount_out", "0")))
        
        return {
            "best_provider": best_quote["provider"],
            "from_token": from_token,
            "to_token": to_token,
            "amount_in": amount,
            "amount_out": best_quote["amount_out"],
            "all_quotes": quotes,
            "price_improvement": self._calculate_price_improvement(quotes)
        }
    
    def _calculate_price_improvement(self, quotes: List[Dict[str, Any]]) -> Dict[str, Any]:
        """计算价格改进（相比单一DEX）"""
        if len(quotes) < 2:
            return {"improvement": 0, "best_vs_second": 0}
        
        amounts_out = [int(q.get("amount_out", "0")) for q in quotes]
        amounts_out.sort(reverse=True)
        
        best = amounts_out[0]
        second = amounts_out[1] if len(amounts_out) > 1 else best
        
        improvement = ((best - second) / second * 100) if second > 0 else 0
        
        return {
            "improvement_percent": round(improvement, 4),
            "best_amount": str(best),
            "second_best_amount": str(second)
        }





