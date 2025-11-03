
import asyncio
import json
from typing import List, Dict, Optional, Any, Tuple
from datetime import datetime
from web3 import Web3
from web3.contract import Contract
import httpx

from .models import (
    SwapRequest, SwapResponse, LiquidityPool, DexInfo, Route,
    SlippageCalculation, GasEstimate, ChainType, DexType, SwapType,
    TokenInfo, CrossChainSwapRequest, CrossChainSwapResponse, SwapTransaction
)
from .dex_apis import DEXAggregatorClient

class DexAggregator:
    """DEX交易聚合器，用于在多个DEX上寻找最优交易路径"""

    def __init__(self):
        # 初始化各链的Web3连接
        self.web3_connections = {}
        self.dex_contracts = {}
        self.dex_configs = self._load_dex_configs()
        self.token_cache = {}
        self.bridge_providers = self._load_bridge_providers()
        self.aggregator_client = DEXAggregatorClient()  # DEX聚合器客户端

        # 初始化各链的RPC连接
        self._initialize_chain_connections()

        # 初始化DEX合约
        self._initialize_dex_contracts()

    def _load_dex_configs(self) -> Dict[str, Dict]:
        """加载DEX配置信息"""
        # 实际应用中应该从配置文件或数据库加载
        return {
            "ethereum": {
                "uniswap_v2": {
                    "name": "Uniswap V2",
                    "type": DexType.UNISWAP_V2,
                    "router_address": "0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D",
                    "factory_address": "0x5C69bEe701ef814a2B6a3EDD4B1652CB9cc5aA6f",
                    "init_code_hash": "0x96e8ac4277198ff8b6f785478aa9a39f403cb768dd02cbee326c3e7da348845f",
                    "fee": 0.3
                },
                "uniswap_v3": {
                    "name": "Uniswap V3",
                    "type": DexType.UNISWAP_V3,
                    "router_address": "0xE592427A0AEce92De3Edee1F18E0157C05861564",
                    "factory_address": "0x1F98431c8aD98523631AE4a59f267346ea31F984",
                    "fee": 0.3  # 默认费率，V3有多种费率
                },
                "sushiswap": {
                    "name": "SushiSwap",
                    "type": DexType.SUSHISWAP,
                    "router_address": "0xd9e1cE17f2641f24aE83637ab66a2cca9C378B9F",
                    "factory_address": "0xC0AEe478e3658e2610c5F7A4A2E1777cE9e4f2Ac",
                    "init_code_hash": "0xe18a34eb0e04b04f8a0a4b6cf1b308a6a9aa3d638c6568a2e4e01a0c6b97d6c1",
                    "fee": 0.3
                }
            },
            "bsc": {
                "pancakeswap": {
                    "name": "PancakeSwap",
                    "type": DexType.PANCAKESWAP,
                    "router_address": "0x10ED43C718714eb63d5aA57B78B54704E256024E",
                    "factory_address": "0xcA143Ce32Fe78f1f7019d7d551a6402fC5350c73",
                    "init_code_hash": "0x00fb7f630766e6a796048ea87d01acd3068e8ff67d078148a3fa3f4a84f69bd5",
                    "fee": 0.25
                }
            },
            "polygon": {
                "quickswap": {
                    "name": "QuickSwap",
                    "type": DexType.QUICKSWAP,
                    "router_address": "0xa5E0829CaCEd8fFDD4De3c43696c57F7D7A678ff",
                    "factory_address": "0x5757371414417b8C6CAad45bAeF941aBc7d3Ab32",
                    "init_code_hash": "0x96e8ac4277198ff8b6f785478aa9a39f403cb768dd02cbee326c3e7da348845f",
                    "fee": 0.3
                }
            },
            "arbitrum": {
                "uniswap_v3": {
                    "name": "Uniswap V3",
                    "type": DexType.UNISWAP_V3,
                    "router_address": "0xE592427A0AEce92De3Edee1F18E0157C05861564",
                    "factory_address": "0x1F98431c8aD98523631AE4a59f267346ea31F984",
                    "fee": 0.3
                }
            },
            "avalanche": {
                "traderjoe": {
                    "name": "TraderJoe",
                    "type": DexType.TRADERJOE,
                    "router_address": "0x60aE616a2155Ee3d9A68541Ba4544862310933d4",
                    "factory_address": "0x9Ad6C38BE94206cA50bb0d90783181662f0Cfa10",
                    "init_code_hash": "0x0bbca9af0511ad1a1da383135cf3a8d2ac620e549ef9f6ae3a4c33c2fed0af91",
                    "fee": 0.3
                }
            },
            "solana": {
                "raydium": {
                    "name": "Raydium",
                    "type": DexType.RAYDIUM,
                    "program_id": "675kPX9MHTjS2zt1qfr1NYHuzeLXfQM9H24wFSUt1Mp8"
                },
                "orca": {
                    "name": "Orca",
                    "type": DexType.ORCA,
                    "program_id": "9W959DqEETiGZocYWCQPaJ6sBmUzgfxXfqqsTE5F5My3"
                }
            }
        }

    def _load_bridge_providers(self) -> Dict[str, Dict]:
        """加载跨链桥提供商信息"""
        # 实际应用中应该从配置文件或数据库加载
        return {
            "multichain": {
                "name": "Multichain",
                "api_url": "https://api.multichain.org/v1"
            },
            "anyswap": {
                "name": "Anyswap",
                "api_url": "https://bridgeapi.anyswap.exchange/v2"
            },
            "synapse": {
                "name": "Synapse",
                "api_url": "https://synapseprotocol.com/api"
            }
        }

    def _initialize_chain_connections(self) -> None:
        """初始化各链的Web3连接"""
        from config import get_rpc_url
        
        chains = ["ethereum", "bsc", "polygon", "arbitrum", "avalanche", "solana"]
        
        for chain in chains:
            if chain == "solana":
                # Solana使用不同的连接方式
                pass  # 这里应该使用Solana的连接方式
            else:
                url = get_rpc_url(chain)
                if url:
                    self.web3_connections[chain] = Web3(Web3.HTTPProvider(url))

    def _initialize_dex_contracts(self) -> None:
        """初始化DEX合约实例"""
        # 加载ABI
        router_abi = self._load_router_abi()
        factory_abi = self._load_factory_abi()

        for chain, dexes in self.dex_configs.items():
            if chain not in self.web3_connections:
                continue

            self.dex_contracts[chain] = {}

            for dex_name, config in dexes.items():
                self.dex_contracts[chain][dex_name] = {}

                # 初始化路由合约
                if "router_address" in config:
                    router_address = config["router_address"]
                    self.dex_contracts[chain][dex_name]["router"] = self.web3_connections[chain].eth.contract(
                        address=router_address,
                        abi=router_abi
                    )

                # 初始化工厂合约
                if "factory_address" in config:
                    factory_address = config["factory_address"]
                    self.dex_contracts[chain][dex_name]["factory"] = self.web3_connections[chain].eth.contract(
                        address=factory_address,
                        abi=factory_abi
                    )

    def _load_router_abi(self) -> List:
        """加载DEX路由合约ABI"""
        # 实际应用中应该从文件加载
        # 这里简化处理，返回一个基本的ABI
        return [
            {
                "inputs": [
                    {"internalType": "uint256", "name": "amountOut", "type": "uint256"},
                    {"internalType": "uint256", "name": "amountInMax", "type": "uint256"},
                    {"internalType": "address[]", "name": "path", "type": "address[]"},
                    {"internalType": "address", "name": "to", "type": "address"},
                    {"internalType": "uint256", "name": "deadline", "type": "uint256"}
                ],
                "name": "swapTokensForExactTokens",
                "outputs": [
                    {"internalType": "uint256[]", "name": "amounts", "type": "uint256[]"}
                ],
                "stateMutability": "payable",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "uint256", "name": "amountIn", "type": "uint256"},
                    {"internalType": "uint256", "name": "amountOutMin", "type": "uint256"},
                    {"internalType": "address[]", "name": "path", "type": "address[]"},
                    {"internalType": "address", "name": "to", "type": "address"},
                    {"internalType": "uint256", "name": "deadline", "type": "uint256"}
                ],
                "name": "swapExactTokensForTokens",
                "outputs": [
                    {"internalType": "uint256[]", "name": "amounts", "type": "uint256[]"}
                ],
                "stateMutability": "payable",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "uint256", "name": "amountIn", "type": "uint256"},
                    {"internalType": "address[]", "name": "path", "type": "address[]"}
                ],
                "name": "getAmountsOut",
                "outputs": [
                    {"internalType": "uint256[]", "name": "amounts", "type": "uint256[]"}
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "uint256", "name": "amountOut", "type": "uint256"},
                    {"internalType": "address[]", "name": "path", "type": "address[]"}
                ],
                "name": "getAmountsIn",
                "outputs": [
                    {"internalType": "uint256[]", "name": "amounts", "type": "uint256[]"}
                ],
                "stateMutability": "view",
                "type": "function"
            }
        ]

    def _load_factory_abi(self) -> List:
        """加载DEX工厂合约ABI"""
        # 实际应用中应该从文件加载
        # 这里简化处理，返回一个基本的ABI
        return [
            {
                "inputs": [
                    {"internalType": "address", "name": "tokenA", "type": "address"},
                    {"internalType": "address", "name": "tokenB", "type": "address"}
                ],
                "name": "getPair",
                "outputs": [
                    {"internalType": "address", "name": "pair", "type": "address"}
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "uint256", "name": "index", "type": "uint256"}
                ],
                "name": "allPairs",
                "outputs": [
                    {"internalType": "address", "name": "pair", "type": "address"}
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [],
                "name": "allPairsLength",
                "outputs": [
                    {"internalType": "uint256", "name": "", "type": "uint256"}
                ],
                "stateMutability": "view",
                "type": "function"
            }
        ]

    async def get_token_info(self, chain: str, token_address: str) -> TokenInfo:
        """获取代币信息"""
        cache_key = f"{chain}_{token_address}"

        # 检查缓存
        if cache_key in self.token_cache:
            return self.token_cache[cache_key]

        # 如果不在缓存中，从区块链获取
        if chain not in self.web3_connections:
            raise ValueError(f"不支持的链: {chain}")

        web3 = self.web3_connections[chain]

        # 标准ERC20 ABI
        erc20_abi = [
            {
                "constant": True,
                "inputs": [],
                "name": "name",
                "outputs": [{"name": "", "type": "string"}],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [],
                "name": "symbol",
                "outputs": [{"name": "", "type": "string"}],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [],
                "name": "decimals",
                "outputs": [{"name": "", "type": "uint8"}],
                "type": "function"
            }
        ]

        contract = web3.eth.contract(address=token_address, abi=erc20_abi)

        try:
            name = contract.functions.name().call()
            symbol = contract.functions.symbol().call()
            decimals = contract.functions.decimals().call()

            token_info = TokenInfo(
                address=token_address,
                symbol=symbol,
                name=name,
                decimals=decimals
            )

            # 缓存代币信息
            self.token_cache[cache_key] = token_info

            return token_info
        except Exception as e:
            raise ValueError(f"获取代币信息失败: {str(e)}")

    def get_supported_dexes(self, chain: Optional[str] = None) -> List[DexInfo]:
        """获取支持的DEX列表"""
        result = []

        if chain:
            if chain in self.dex_configs:
                for dex_name, config in self.dex_configs[chain].items():
                    result.append(DexInfo(
                        name=config["name"],
                        type=config["type"],
                        chain=ChainType(chain),
                        router_address=config.get("router_address", ""),
                        factory_address=config.get("factory_address", ""),
                        init_code_hash=config.get("init_code_hash"),
                        fee=config.get("fee")
                    ))
        else:
            for chain_name, dexes in self.dex_configs.items():
                for dex_name, config in dexes.items():
                    result.append(DexInfo(
                        name=config["name"],
                        type=config["type"],
                        chain=ChainType(chain_name),
                        router_address=config.get("router_address", ""),
                        factory_address=config.get("factory_address", ""),
                        init_code_hash=config.get("init_code_hash"),
                        fee=config.get("fee")
                    ))

        return result

    async def get_liquidity_pools(
        self, 
        chain: str, 
        token_a: Optional[str] = None, 
        token_b: Optional[str] = None,
        limit: int = 50
    ) -> List[LiquidityPool]:
        """获取流动性池信息"""
        if chain not in self.dex_configs:
            raise ValueError(f"不支持的链: {chain}")

        pools = []

        # 如果指定了代币对，则查找特定池子
        if token_a and token_b:
            for dex_name, config in self.dex_configs[chain].items():
                if "factory_address" not in config:
                    continue

                # 获取池地址
                pair_address = self._get_pair_address(chain, dex_name, token_a, token_b)
                if not pair_address:
                    continue

                # 获取池信息
                pool_info = await self._get_pool_info(chain, dex_name, pair_address, token_a, token_b)
                if pool_info:
                    pools.append(pool_info)

                    if len(pools) >= limit:
                        break
        else:
            # 否则获取所有池子
            for dex_name, config in self.dex_configs[chain].items():
                if "factory_address" not in config:
                    continue

                dex_pools = await self._get_all_pools_for_dex(chain, dex_name, limit)
                pools.extend(dex_pools)

                if len(pools) >= limit:
                    break

        return pools[:limit]

    def _get_pair_address(self, chain: str, dex_name: str, token_a: str, token_b: str) -> Optional[str]:
        """获取交易对地址"""
        if chain not in self.dex_contracts or dex_name not in self.dex_contracts[chain]:
            return None

        if "factory" not in self.dex_contracts[chain][dex_name]:
            return None

        try:
            factory = self.dex_contracts[chain][dex_name]["factory"]
            pair_address = factory.functions.getPair(token_a, token_b).call()

            # 如果返回的是零地址，说明交易对不存在
            if pair_address == "0x0000000000000000000000000000000000000000":
                return None

            return pair_address
        except Exception:
            return None

    async def _get_pool_info(
        self, 
        chain: str, 
        dex_name: str, 
        pair_address: str, 
        token_a: str, 
        token_b: str
    ) -> Optional[LiquidityPool]:
        """获取单个池子信息"""
        if chain not in self.dex_configs:
            return None

        dex_config = self.dex_configs[chain][dex_name]

        try:
            # 获取代币信息
            token_a_info = await self.get_token_info(chain, token_a)
            token_b_info = await self.get_token_info(chain, token_b)

            # 获取池子储备量
            reserves = self._get_pair_reserves(chain, pair_address)
            if not reserves:
                return None

            # 创建DEX信息
            dex_info = DexInfo(
                name=dex_config["name"],
                type=dex_config["type"],
                chain=ChainType(chain),
                router_address=dex_config.get("router_address", ""),
                factory_address=dex_config.get("factory_address", ""),
                fee=dex_config.get("fee")
            )

            # 创建流动性池信息
            pool = LiquidityPool(
                address=pair_address,
                token_a=token_a_info,
                token_b=token_b_info,
                reserve_a=reserves[0],
                reserve_b=reserves[1],
                dex=dex_info,
                fee=dex_config.get("fee")
            )

            return pool
        except Exception as e:
            print(f"获取池子信息失败: {str(e)}")
            return None

    def _get_pair_reserves(self, chain: str, pair_address: str) -> Optional[List[str]]:
        """获取交易对储备量"""
        if chain not in self.web3_connections:
            return None

        web3 = self.web3_connections[chain]

        # ERC20对合约ABI
        pair_abi = [
            {
                "constant": True,
                "inputs": [],
                "name": "getReserves",
                "outputs": [
                    {"name": "_reserve0", "type": "uint112"},
                    {"name": "_reserve1", "type": "uint112"},
                    {"name": "_blockTimestampLast", "type": "uint32"}
                ],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [],
                "name": "token0",
                "outputs": [{"name": "", "type": "address"}],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [],
                "name": "token1",
                "outputs": [{"name": "", "type": "address"}],
                "type": "function"
            }
        ]

        try:
            pair_contract = web3.eth.contract(address=pair_address, abi=pair_abi)
            reserves = pair_contract.functions.getReserves().call()
            return [str(reserves[0]), str(reserves[1])]
        except Exception:
            return None

    async def _get_all_pools_for_dex(self, chain: str, dex_name: str, limit: int) -> List[LiquidityPool]:
        """获取指定DEX的所有池子"""
        # 实际应用中应该使用索引或专门的API
        # 这里简化处理，只返回一个空列表
        return []

    async def get_swap_quote(self, request: SwapRequest) -> SwapResponse:
        """获取交易报价（优先使用聚合器）"""
        # 获取代币信息
        token_in_info = await self.get_token_info(request.chain, request.token_in)
        token_out_info = await self.get_token_info(request.chain, request.token_out)

        # 首先尝试使用聚合器获取最优报价
        aggregator_quote = None
        try:
            aggregator_quote = await self.aggregator_client.get_best_quote(
                chain=request.chain,
                from_token=request.token_in,
                to_token=request.token_out,
                amount=request.amount_in
            )
        except Exception as e:
            logger.warning(f"聚合器报价失败: {e}")

        # 如果聚合器成功，使用聚合器报价
        if aggregator_quote:
            # 获取所有可能的交易路径（用于显示对比）
            routes = await self.get_optimal_routes(
                chain=request.chain,
                token_in=request.token_in,
                token_out=request.token_out,
                amount_in=request.amount_in,
                dexes=request.dexes
            )

            # 计算价格影响
            price_impact = self._calculate_price_impact(
                amount_in=request.amount_in,
                amount_out=aggregator_quote["amount_out"],
                route=None
            )

            # 估算Gas
            gas_estimate = await self.estimate_gas(request)

            # 创建响应（包含聚合器信息）
            response = SwapResponse(
                input_token=token_in_info,
                output_token=token_out_info,
                input_amount=request.amount_in,
                output_amount=aggregator_quote["amount_out"],
                price=self._calculate_price(
                    amount_in=request.amount_in,
                    amount_out=aggregator_quote["amount_out"],
                    token_in_decimals=token_in_info.decimals,
                    token_out_decimals=token_out_info.decimals
                ),
                price_impact=price_impact,
                routes=routes,
                best_route=routes[0] if routes else None,
                gas_estimate=gas_estimate.gas_limit if gas_estimate else None
            )
            
            # 添加聚合器信息（如果有的话）
            if hasattr(response, '__dict__'):
                response.__dict__['aggregator_info'] = {
                    "provider": aggregator_quote["best_provider"],
                    "price_improvement": aggregator_quote.get("price_improvement", {}),
                    "all_quotes": aggregator_quote.get("all_quotes", [])
                }

            return response

        # 如果聚合器失败，使用原有逻辑
        routes = await self.get_optimal_routes(
            chain=request.chain,
            token_in=request.token_in,
            token_out=request.token_out,
            amount_in=request.amount_in,
            dexes=request.dexes
        )

        if not routes:
            raise ValueError("无法找到交易路径")

        # 选择最佳路径
        best_route = max(routes, key=lambda r: float(r.output_amount))

        # 计算价格影响
        price_impact = self._calculate_price_impact(
            amount_in=request.amount_in,
            amount_out=best_route.output_amount,
            route=best_route
        )

        # 估算Gas
        gas_estimate = await self.estimate_gas(request)

        # 创建响应
        response = SwapResponse(
            input_token=token_in_info,
            output_token=token_out_info,
            input_amount=request.amount_in,
            output_amount=best_route.output_amount,
            price=self._calculate_price(
                amount_in=request.amount_in,
                amount_out=best_route.output_amount,
                token_in_decimals=token_in_info.decimals,
                token_out_decimals=token_out_info.decimals
            ),
            price_impact=price_impact,
            routes=routes,
            best_route=best_route,
            gas_estimate=gas_estimate.gas_limit if gas_estimate else None
        )

        return response

    async def get_optimal_routes(
        self,
        chain: str,
        token_in: str,
        token_out: str,
        amount_in: str,
        dexes: Optional[List[str]] = None
    ) -> List[Route]:
        """获取最优交易路径"""
        if chain not in self.dex_configs:
            raise ValueError(f"不支持的链: {chain}")

        routes = []

        # 如果没有指定DEX，则使用所有支持的DEX
        if not dexes:
            dexes = list(self.dex_configs[chain].keys())

        # 对于每个DEX，计算交易路径
        for dex_name in dexes:
            if dex_name not in self.dex_configs[chain]:
                continue

            try:
                # 计算输出金额
                amounts_out = await self._calculate_amounts_out(
                    chain=chain,
                    dex_name=dex_name,
                    token_in=token_in,
                    token_out=token_out,
                    amount_in=amount_in
                )

                if not amounts_out:
                    continue

                # 创建路径
                route = Route(
                    dexes=[DexInfo(
                        name=self.dex_configs[chain][dex_name]["name"],
                        type=self.dex_configs[chain][dex_name]["type"],
                        chain=ChainType(chain),
                        router_address=self.dex_configs[chain][dex_name].get("router_address", ""),
                        fee=self.dex_configs[chain][dex_name].get("fee")
                    )],
                    path=[token_in, token_out],
                    amounts=amounts_out,
                    output_amount=amounts_out[-1]
                )

                routes.append(route)
            except Exception as e:
                print(f"计算DEX {dex_name} 的交易路径失败: {str(e)}")
                continue

        # 如果没有找到直接路径，尝试多跳路径
        if not routes:
            routes = await self._find_multi_hop_routes(
                chain=chain,
                token_in=token_in,
                token_out=token_out,
                amount_in=amount_in,
                dexes=dexes
            )

        # 按输出金额排序
        routes.sort(key=lambda r: float(r.output_amount), reverse=True)

        return routes

    async def _calculate_amounts_out(
        self,
        chain: str,
        dex_name: str,
        token_in: str,
        token_out: str,
        amount_in: str
    ) -> Optional[List[str]]:
        """计算给定输入金额的输出金额"""
        if chain not in self.dex_contracts or dex_name not in self.dex_contracts[chain]:
            return None

        if "router" not in self.dex_contracts[chain][dex_name]:
            return None

        try:
            router = self.dex_contracts[chain][dex_name]["router"]
            amounts_out = router.functions.getAmountsOut(
                int(amount_in),
                [token_in, token_out]
            ).call()

            return [str(amount) for amount in amounts_out]
        except Exception:
            return None

    async def _find_multi_hop_routes(
        self,
        chain: str,
        token_in: str,
        token_out: str,
        amount_in: str,
        dexes: List[str]
    ) -> List[Route]:
        """查找多跳交易路径"""
        # 实际应用中应该使用图算法查找最优路径
        # 这里简化处理，只返回一个空列表
        return []

    def _calculate_price(
        self,
        amount_in: str,
        amount_out: str,
        token_in_decimals: int,
        token_out_decimals: int
    ) -> str:
        """计算交易价格"""
        try:
            # 转换为实际数量
            amount_in_float = float(amount_in) / (10 ** token_in_decimals)
            amount_out_float = float(amount_out) / (10 ** token_out_decimals)

            # 计算价格
            price = amount_out_float / amount_in_float

            return str(price)
        except Exception:
            return "0"

    def _calculate_price_impact(
        self,
        amount_in: str,
        amount_out: str,
        route: Route
    ) -> float:
        """计算价格影响"""
        # 实际应用中应该根据池子储备量计算
        # 这里简化处理，返回一个固定值
        return 0.5  # 0.5%

    async def calculate_slippage(self, request: SwapRequest) -> SlippageCalculation:
        """计算交易滑点"""
        # 获取报价
        quote = await self.get_swap_quote(request)

        # 计算最小输出金额
        expected_output = float(quote.output_amount)
        minimum_output = expected_output * (1 - request.slippage / 100)

        # 计算滑点百分比
        slippage_percentage = request.slippage

        return SlippageCalculation(
            input_amount=request.amount_in,
            expected_output=quote.output_amount,
            minimum_output=str(minimum_output),
            slippage_percentage=slippage_percentage,
            acceptable_slippage=request.slippage,
            is_within_tolerance=True
        )

    async def estimate_gas(self, request: SwapRequest) -> GasEstimate:
        """估算Gas费用"""
        if request.chain not in self.web3_connections:
            raise ValueError(f"不支持的链: {request.chain}")

        web3 = self.web3_connections[request.chain]

        try:
            # 获取当前Gas价格
            gas_price = web3.eth.gas_price

            # 估算Gas限制
            # 实际应用中应该根据具体交易估算
            gas_limit = "200000"  # 简化处理

            # 计算总费用
            total_cost = str(int(gas_limit) * gas_price)

            # 转换为Gwei
            gas_price_gwei = web3.from_wei(gas_price, 'gwei')

            return GasEstimate(
                gas_limit=gas_limit,
                gas_price=str(gas_price_gwei),
                total_cost=total_cost
            )
        except Exception as e:
            raise ValueError(f"估算Gas失败: {str(e)}")

    async def execute_swap(self, request: SwapRequest) -> Dict[str, Any]:
        """执行交易"""
        # 实际应用中应该构建并执行交易
        # 这里简化处理，只返回一个模拟结果

        # 获取报价
        quote = await self.get_swap_quote(request)

        # 模拟交易哈希
        import time
        import random
        tx_hash = "0x" + "".join([random.choice("0123456789abcdef") for _ in range(64)])

        return {
            "success": True,
            "transaction_hash": tx_hash,
            "input_amount": request.amount_in,
            "output_amount": quote.best_route.output_amount,
            "gas_used": "185000",
            "timestamp": int(time.time())
        }

    async def cross_chain_swap(
        self,
        chain_from: str,
        chain_to: str,
        token_in: str,
        token_out: str,
        amount_in: str,
        slippage: float
    ) -> Dict[str, Any]:
        """执行跨链交易"""
        # 实际应用中应该使用跨链桥协议
        # 这里简化处理，只返回一个模拟结果

        # 获取代币信息
        token_in_info = await self.get_token_info(chain_from, token_in)
        token_out_info = await self.get_token_info(chain_to, token_out)

        # 模拟输出金额
        import random
        output_amount = str(float(amount_in) * 0.98 * random.uniform(0.95, 1.05))

        # 模拟交易哈希
        tx_hash = "0x" + "".join([random.choice("0123456789abcdef") for _ in range(64)])

        return {
            "success": True,
            "transaction_hash": tx_hash,
            "input_amount": amount_in,
            "output_amount": output_amount,
            "bridge_fee": str(float(amount_in) * 0.005),  # 0.5% 桥接费用
            "estimated_time": 15,  # 15分钟
            "bridge_provider": "Multichain",
            "steps": [
                {
                    "chain": chain_from,
                    "action": "approve",
                    "description": f"批准 {token_in_info.symbol} 用于桥接"
                },
                {
                    "chain": chain_from,
                    "action": "swap",
                    "description": f"将 {token_in_info.symbol} 发送到跨链桥"
                },
                {
                    "chain": chain_to,
                    "action": "receive",
                    "description": f"在 {chain_to} 上接收 {token_out_info.symbol}"
                }
            ]
        }
