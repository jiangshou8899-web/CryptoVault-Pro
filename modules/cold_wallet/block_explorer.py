"""
区块浏览器数据校验模块
支持Etherscan、BSCScan、PolygonScan、Solscan等
"""
import httpx
from typing import Dict, Optional, Any, List
from datetime import datetime
from utils.logger import logger
from config import get_settings


class BlockExplorer:
    """区块浏览器API客户端"""
    
    def __init__(self):
        self.settings = get_settings()
        self.explorers = self._init_explorers()
        self._client = None
    
    @property
    def client(self):
        """懒加载HTTP客户端"""
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=30.0)
        return self._client
    
    def _init_explorers(self) -> Dict[str, Dict[str, str]]:
        """初始化区块浏览器配置"""
        return {
            "ethereum": {
                "api_url": "https://api.etherscan.io/api",
                "explorer_url": "https://etherscan.io",
                "api_key": self.settings.INFURA_API_KEY or "",  # 需要从配置获取实际的API key
                "chain_id": 1
            },
            "bsc": {
                "api_url": "https://api.bscscan.com/api",
                "explorer_url": "https://bscscan.com",
                "api_key": "",
                "chain_id": 56
            },
            "polygon": {
                "api_url": "https://api.polygonscan.com/api",
                "explorer_url": "https://polygonscan.com",
                "api_key": "",
                "chain_id": 137
            },
            "arbitrum": {
                "api_url": "https://api.arbiscan.io/api",
                "explorer_url": "https://arbiscan.io",
                "api_key": "",
                "chain_id": 42161
            },
            "avalanche": {
                "api_url": "https://api.snowtrace.io/api",
                "explorer_url": "https://snowtrace.io",
                "api_key": "",
                "chain_id": 43114
            },
            "solana": {
                "api_url": "https://api.solscan.io",
                "explorer_url": "https://solscan.io",
                "api_key": "",
                "chain_id": "mainnet-beta"
            }
        }
    
    async def get_balance(
        self,
        address: str,
        chain: str,
        token_address: Optional[str] = None
    ) -> Dict[str, Any]:
        """获取地址余额（原生币或代币）"""
        if chain not in self.explorers:
            raise ValueError(f"不支持的链: {chain}")
        
        explorer = self.explorers[chain]
        
        try:
            if chain == "solana":
                # Solana使用不同的API
                return await self._get_solana_balance(address)
            
            # EVM链使用区块浏览器API
            if token_address:
                # 获取代币余额
                return await self._get_token_balance(address, token_address, explorer)
            else:
                # 获取原生币余额
                return await self._get_native_balance(address, explorer)
        
        except Exception as e:
            logger.error(f"获取余额失败: {chain} - {address}, 错误: {e}")
            raise
    
    async def _get_native_balance(
        self,
        address: str,
        explorer: Dict[str, str]
    ) -> Dict[str, Any]:
        """获取原生币余额（ETH、BNB等）"""
        params = {
            "module": "account",
            "action": "balance",
            "address": address,
            "tag": "latest",
            "apikey": explorer["api_key"]
        }
        
        async with self.client as client:
            response = await client.get(explorer["api_url"], params=params)
            data = response.json()
        
        if data.get("status") == "1":
            balance_wei = int(data.get("result", "0"))
            balance = balance_wei / 1e18  # 转换为ETH单位
            
            return {
                "address": address,
                "balance": balance,
                "balance_wei": str(balance_wei),
                "chain": explorer.get("chain_id"),
                "timestamp": datetime.now().isoformat(),
                "source": explorer["explorer_url"],
                "verified": True
            }
        else:
            raise ValueError(f"获取余额失败: {data.get('message', 'Unknown error')}")
    
    async def _get_token_balance(
        self,
        address: str,
        token_address: str,
        explorer: Dict[str, str]
    ) -> Dict[str, Any]:
        """获取ERC20代币余额"""
        params = {
            "module": "account",
            "action": "tokenbalance",
            "contractaddress": token_address,
            "address": address,
            "tag": "latest",
            "apikey": explorer["api_key"]
        }
        
        async with self.client as client:
            response = await client.get(explorer["api_url"], params=params)
            data = response.json()
        
        if data.get("status") == "1":
            balance = int(data.get("result", "0"))
            
            # 获取代币信息
            token_info = await self.get_token_info(token_address, explorer)
            decimals = token_info.get("decimals", 18)
            balance_formatted = balance / (10 ** decimals)
            
            return {
                "address": address,
                "token_address": token_address,
                "balance": balance_formatted,
                "balance_raw": str(balance),
                "decimals": decimals,
                "symbol": token_info.get("symbol", ""),
                "chain": explorer.get("chain_id"),
                "timestamp": datetime.now().isoformat(),
                "source": explorer["explorer_url"],
                "verified": True
            }
        else:
            raise ValueError(f"获取代币余额失败: {data.get('message', 'Unknown error')}")
    
    async def _get_solana_balance(self, address: str) -> Dict[str, Any]:
        """获取Solana地址余额"""
        url = f"{self.explorers['solana']['api_url']}/account?address={address}"
        
        try:
            async with self.client as client:
                response = await client.get(url)
                data = response.json()
            
            if response.status_code == 200:
                sol_balance = data.get("data", {}).get("lamports", 0) / 1e9
                
                return {
                    "address": address,
                    "balance": sol_balance,
                    "balance_lamports": data.get("data", {}).get("lamports", 0),
                    "chain": "solana",
                    "timestamp": datetime.now().isoformat(),
                    "source": self.explorers["solana"]["explorer_url"],
                    "verified": True
                }
            else:
                raise ValueError(f"获取Solana余额失败: {response.status_code}")
        except Exception as e:
            logger.error(f"获取Solana余额失败: {e}")
            raise
    
    async def get_token_info(
        self,
        token_address: str,
        explorer: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """获取代币信息"""
        if explorer is None:
            explorer = self.explorers["ethereum"]
        
        params = {
            "module": "token",
            "action": "tokeninfo",
            "contractaddress": token_address,
            "apikey": explorer["api_key"]
        }
        
        try:
            async with self.client as client:
                response = await client.get(explorer["api_url"], params=params)
                data = response.json()
            
            if data.get("status") == "1" and data.get("result"):
                token_data = data["result"][0] if isinstance(data["result"], list) else data["result"]
                
                return {
                    "address": token_address,
                    "name": token_data.get("tokenName", ""),
                    "symbol": token_data.get("symbol", ""),
                    "decimals": int(token_data.get("decimals", 18)),
                    "total_supply": token_data.get("totalSupply", "0"),
                    "verified": True
                }
            else:
                # 如果API不支持，返回基础信息
                return {
                    "address": token_address,
                    "name": "",
                    "symbol": "",
                    "decimals": 18,
                    "total_supply": "0",
                    "verified": False
                }
        except Exception as e:
            logger.warning(f"获取代币信息失败: {e}")
            return {
                "address": token_address,
                "verified": False
            }
    
    async def get_transactions(
        self,
        address: str,
        chain: str,
        start_block: int = 0,
        end_block: int = 99999999,
        page: int = 1,
        offset: int = 100
    ) -> List[Dict[str, Any]]:
        """获取交易历史"""
        if chain not in self.explorers:
            raise ValueError(f"不支持的链: {chain}")
        
        if chain == "solana":
            return await self._get_solana_transactions(address)
        
        explorer = self.explorers[chain]
        
        params = {
            "module": "account",
            "action": "txlist",
            "address": address,
            "startblock": start_block,
            "endblock": end_block,
            "page": page,
            "offset": offset,
            "sort": "desc",
            "apikey": explorer["api_key"]
        }
        
        try:
            async with self.client as client:
                response = await client.get(explorer["api_url"], params=params)
                data = response.json()
            
            if data.get("status") == "1":
                return data.get("result", [])
            else:
                logger.warning(f"获取交易历史失败: {data.get('message')}")
                return []
        except Exception as e:
            logger.error(f"获取交易历史异常: {e}")
            return []
    
    async def _get_solana_transactions(self, address: str) -> List[Dict[str, Any]]:
        """获取Solana交易历史"""
        url = f"{self.explorers['solana']['api_url']}/transaction/list"
        params = {"account": address, "limit": 100}
        
        try:
            async with self.client as client:
                response = await client.get(url, params=params)
                data = response.json()
            
            if response.status_code == 200:
                return data.get("data", [])
            return []
        except Exception as e:
            logger.error(f"获取Solana交易历史失败: {e}")
            return []
    
    async def verify_balance(
        self,
        address: str,
        chain: str,
        expected_balance: float,
        tolerance: float = 0.0001
    ) -> Dict[str, Any]:
        """验证余额（与期望值对比）"""
        try:
            actual_balance_data = await self.get_balance(address, chain)
            actual_balance = actual_balance_data["balance"]
            
            difference = abs(actual_balance - expected_balance)
            is_consistent = difference <= tolerance
            
            return {
                "address": address,
                "chain": chain,
                "expected_balance": expected_balance,
                "actual_balance": actual_balance,
                "difference": difference,
                "is_consistent": is_consistent,
                "tolerance": tolerance,
                "timestamp": datetime.now().isoformat(),
                "source": self.explorers.get(chain, {}).get("explorer_url", "")
            }
        except Exception as e:
            logger.error(f"验证余额失败: {e}")
            return {
                "address": address,
                "chain": chain,
                "is_consistent": False,
                "error": str(e)
            }
    
    async def get_transaction_details(
        self,
        tx_hash: str,
        chain: str
    ) -> Optional[Dict[str, Any]]:
        """获取交易详情"""
        if chain not in self.explorers:
            raise ValueError(f"不支持的链: {chain}")
        
        explorer = self.explorers[chain]
        
        if chain == "solana":
            return await self._get_solana_transaction(tx_hash)
        
        params = {
            "module": "proxy",
            "action": "eth_getTransactionByHash",
            "txhash": tx_hash,
            "apikey": explorer["api_key"]
        }
        
        try:
            async with self.client as client:
                response = await client.get(explorer["api_url"], params=params)
                data = response.json()
            
            if data.get("status") == "1":
                return data.get("result")
            return None
        except Exception as e:
            logger.error(f"获取交易详情失败: {e}")
            return None
    
    async def _get_solana_transaction(self, tx_hash: str) -> Optional[Dict[str, Any]]:
        """获取Solana交易详情"""
        url = f"{self.explorers['solana']['api_url']}/transaction/{tx_hash}"
        
        try:
            async with self.client as client:
                response = await client.get(url)
                data = response.json()
            
            if response.status_code == 200:
                return data.get("data")
            return None
        except Exception as e:
            logger.error(f"获取Solana交易详情失败: {e}")
            return None
    
    async def close(self):
        """关闭HTTP客户端"""
        if self._client is not None:
            await self._client.aclose()
            self._client = None
    
    def __del__(self):
        """析构函数，确保资源清理"""
        # 注意：在析构函数中不能使用await，这里只是保险措施
        # 实际应用中应该使用context manager或显式调用close()
        pass

