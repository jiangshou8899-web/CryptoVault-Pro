"""
跨链桥客户端
支持Stargate、Axelar等跨链桥
"""
import httpx
from typing import Dict, Optional, Any, List
from utils.logger import logger
from config import get_settings


class StargateBridge:
    """Stargate跨链桥客户端"""
    
    def __init__(self):
        self.base_url = "https://stargateapi.network"
        self.client = httpx.AsyncClient(timeout=60.0)  # 跨链交易需要更长时间
    
    async def get_quote(
        self,
        chain_from: str,
        chain_to: str,
        token: str,
        amount: str
    ) -> Optional[Dict[str, Any]]:
        """获取跨链转账报价"""
        try:
            # Stargate API端点
            url = f"{self.base_url}/quote"
            params = {
                "chainId": self._get_chain_id(chain_from),
                "token": token,
                "amount": amount,
                "toChainId": self._get_chain_id(chain_to)
            }
            
            async with self.client as client:
                response = await client.get(url, params=params)
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "provider": "stargate",
                        "chain_from": chain_from,
                        "chain_to": chain_to,
                        "token": token,
                        "amount_in": amount,
                        "amount_out": data.get("amountOut", "0"),
                        "fee": data.get("fee", "0"),
                        "estimated_time": data.get("estimatedTime", 15),  # 分钟
                        "route": data.get("route", [])
                    }
            return None
        except Exception as e:
            logger.error(f"Stargate报价失败: {e}")
            return None
    
    def _get_chain_id(self, chain: str) -> int:
        """获取链ID"""
        chain_ids = {
            "ethereum": 1,
            "bsc": 56,
            "polygon": 137,
            "arbitrum": 42161,
            "avalanche": 43114,
            "optimism": 10
        }
        return chain_ids.get(chain.lower(), 1)


class AxelarBridge:
    """Axelar跨链桥客户端"""
    
    def __init__(self):
        self.base_url = "https://api.axelar.network"
        self.client = httpx.AsyncClient(timeout=60.0)
    
    async def get_quote(
        self,
        chain_from: str,
        chain_to: str,
        token: str,
        amount: str
    ) -> Optional[Dict[str, Any]]:
        """获取跨链转账报价"""
        try:
            # Axelar API端点
            url = f"{self.base_url}/transfer/quote"
            params = {
                "sourceChain": chain_from,
                "destinationChain": chain_to,
                "asset": token,
                "amount": amount
            }
            
            async with self.client as client:
                response = await client.get(url, params=params)
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "provider": "axelar",
                        "chain_from": chain_from,
                        "chain_to": chain_to,
                        "token": token,
                        "amount_in": amount,
                        "amount_out": data.get("amountOut", "0"),
                        "fee": data.get("fee", "0"),
                        "estimated_time": data.get("estimatedTime", 20),
                        "route": data.get("route", [])
                    }
            return None
        except Exception as e:
            logger.error(f"Axelar报价失败: {e}")
            return None


class CrossChainBridge:
    """跨链桥聚合器"""
    
    def __init__(self):
        self.stargate = StargateBridge()
        self.axelar = AxelarBridge()
    
    async def get_best_route(
        self,
        chain_from: str,
        chain_to: str,
        token: str,
        amount: str
    ) -> Optional[Dict[str, Any]]:
        """获取最优跨链路由"""
        quotes = []
        
        # 获取Stargate报价
        stargate_quote = await self.stargate.get_quote(chain_from, chain_to, token, amount)
        if stargate_quote:
            quotes.append(stargate_quote)
        
        # 获取Axelar报价
        axelar_quote = await self.axelar.get_quote(chain_from, chain_to, token, amount)
        if axelar_quote:
            quotes.append(axelar_quote)
        
        if not quotes:
            return None
        
        # 选择输出金额最大的（或费用最低的）
        best = max(quotes, key=lambda q: int(q.get("amount_out", "0")))
        best["all_quotes"] = quotes
        
        return best
    
    async def execute_bridge(
        self,
        chain_from: str,
        chain_to: str,
        token: str,
        amount: str,
        recipient: str,
        provider: Optional[str] = None
    ) -> Dict[str, Any]:
        """执行跨链转账（构建交易）"""
        # 实际应用中应该构建并发送交易
        # 这里返回交易构建信息
        
        if provider:
            if provider.lower() == "stargate":
                quote = await self.stargate.get_quote(chain_from, chain_to, token, amount)
            elif provider.lower() == "axelar":
                quote = await self.axelar.get_quote(chain_from, chain_to, token, amount)
            else:
                raise ValueError(f"不支持的桥: {provider}")
        else:
            quote = await self.get_best_route(chain_from, chain_to, token, amount)
        
        if not quote:
            raise ValueError("无法获取跨链报价")
        
        # 模拟交易哈希
        import random
        tx_hash = "0x" + "".join([random.choice("0123456789abcdef") for _ in range(64)])
        
        return {
            "provider": quote["provider"],
            "chain_from": chain_from,
            "chain_to": chain_to,
            "token": token,
            "amount": amount,
            "recipient": recipient,
            "transaction_hash": tx_hash,
            "estimated_time": quote.get("estimated_time", 15),
            "steps": [
                {
                    "chain": chain_from,
                    "action": "approve",
                    "description": f"在{chain_from}上批准代币"
                },
                {
                    "chain": chain_from,
                    "action": "lock",
                    "description": f"锁定代币到跨链桥"
                },
                {
                    "chain": chain_to,
                    "action": "mint",
                    "description": f"在{chain_to}上铸造代币"
                }
            ]
        }





