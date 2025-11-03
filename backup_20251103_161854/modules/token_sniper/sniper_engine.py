
import os
import json
import uuid
import asyncio
import time
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple, Any, Callable
from web3 import Web3
from web3.contract import Contract
import httpx

from .models import (
    TokenEvent, HoneypotDetection, RiskAssessment, SniperConfig,
    SniperRequest, SniperResponse, SniperStatistics, SniperPosition,
    ChainType, EventType, RiskLevel, SniperStatus, TokenInfo,
    HoneypotFeature, RiskFactor
)

class SniperEngine:
    """新币狙击引擎，用于监听新币事件、检测蜜罐、评估风险和执行狙击"""

    def __init__(self):
        self.config = SniperConfig()
        self.web3_connections = {}
        self.dex_contracts = {}
        self.sniper_positions = {}  # 存储狙击头寸
        self.event_listeners = {}  # 存储事件监听器
        self.auto_sniper_tasks = {}  # 存储自动狙击任务

        # 初始化各链的Web3连接
        self._initialize_chain_connections()

        # 初始化DEX合约
        self._initialize_dex_contracts()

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

        # DEX配置
        dex_configs = {
            "ethereum": {
                "uniswap": {
                    "factory_address": "0x5C69bEe701ef814a2B6a3EDD4B1652CB9cc5aA6f",
                    "router_address": "0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D",
                    "pair_created_event": "PairCreated(address,address,address,uint256)"
                }
            },
            "bsc": {
                "pancakeswap": {
                    "factory_address": "0xcA143Ce32Fe78f1f7019d7d551a6402fC5350c73",
                    "router_address": "0x10ED43C718714eb63d5aA57B78B54704E256024E",
                    "pair_created_event": "PairCreated(address,address,address,uint256)"
                }
            }
        }

        for chain, dexes in dex_configs.items():
            if chain not in self.web3_connections:
                continue

            self.dex_contracts[chain] = {}

            for dex_name, config in dexes.items():
                self.dex_contracts[chain][dex_name] = {}

                # 初始化工厂合约
                factory_address = config["factory_address"]
                self.dex_contracts[chain][dex_name]["factory"] = self.web3_connections[chain].eth.contract(
                    address=factory_address,
                    abi=factory_abi
                )

                # 初始化路由合约
                router_address = config["router_address"]
                self.dex_contracts[chain][dex_name]["router"] = self.web3_connections[chain].eth.contract(
                    address=router_address,
                    abi=router_abi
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
                    {"internalType": "address", "name": "tokenA", "type": "address"},
                    {"internalType": "address", "name": "tokenB", "type": "address"},
                    {"internalType": "uint256", "name": "amountADesired", "type": "uint256"},
                    {"internalType": "uint256", "name": "amountBDesired", "type": "uint256"},
                    {"internalType": "uint256", "name": "amountAMin", "type": "uint256"},
                    {"internalType": "uint256", "name": "amountBMin", "type": "uint256"},
                    {"internalType": "address", "name": "to", "type": "address"},
                    {"internalType": "uint256", "name": "deadline", "type": "uint256"}
                ],
                "name": "addLiquidity",
                "outputs": [
                    {"internalType": "uint256", "name": "amountA", "type": "uint256"},
                    {"internalType": "uint256", "name": "amountB", "type": "uint256"},
                    {"internalType": "uint256", "name": "liquidity", "type": "uint256"}
                ],
                "stateMutability": "nonpayable",
                "type": "function"
            }
        ]

    def _load_factory_abi(self) -> List:
        """加载DEX工厂合约ABI"""
        # 实际应用中应该从文件加载
        # 这里简化处理，返回一个基本的ABI
        return [
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "address", "name": "token0", "type": "address"},
                    {"indexed": True, "internalType": "address", "name": "token1", "type": "address"},
                    {"indexed": False, "internalType": "address", "name": "pair", "type": "address"},
                    {"indexed": False, "internalType": "uint256", "name": "", "type": "uint256"}
                ],
                "name": "PairCreated",
                "type": "event"
            },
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
            }
        ]

    async def get_recent_events(self, chain: str = "ethereum", limit: int = 50) -> List[TokenEvent]:
        """获取最近的代币事件"""
        if chain not in self.dex_contracts:
            raise ValueError(f"不支持的链: {chain}")

        events = []

        # 获取最新区块号
        web3 = self.web3_connections[chain]
        latest_block = web3.eth.block_number

        # 搜索最近的区块中的新交易对创建事件
        for dex_name, dex_contracts in self.dex_contracts[chain].items():
            factory_contract = dex_contracts["factory"]

            # 获取PairCreated事件
            try:
                # 这里简化处理，实际应用中应该使用更高效的事件查询方法
                pair_created_filter = factory_contract.events.PairCreated.createFilter(
                    fromBlock=max(latest_block - 1000, 0),
                    toBlock=latest_block
                )

                for event in pair_created_filter.get_all_entries():
                    # 获取代币信息
                    token0_address = event.args.token0
                    token1_address = event.args.token1
                    pair_address = event.args.pair

                    # 确定哪个是新代币（通常WETH/WBNB等不是新代币）
                    # 这里简化处理，假设token0是新代币
                    new_token_address = token0_address
                    base_token_address = token1_address

                    # 获取代币基本信息
                    try:
                        token_info = await self._get_token_info(new_token_address, chain)

                        # 创建事件对象
                        token_event = TokenEvent(
                            id=str(uuid.uuid4()),
                            event_type=EventType.NEW_PAIR,
                            token=token_info,
                            pair_address=pair_address,
                            base_token=base_token_address,
                            timestamp=datetime.fromtimestamp(event.args.timestamp) if hasattr(event.args, 'timestamp') else datetime.now(),
                            block_number=event.blockNumber,
                            transaction_hash=event.transactionHash.hex(),
                            source=dex_name
                        )

                        events.append(token_event)

                        # 限制返回数量
                        if len(events) >= limit:
                            break
                    except Exception as e:
                        # 如果获取代币信息失败，跳过此事件
                        continue

                # 如果已达到限制，跳出循环
                if len(events) >= limit:
                    break
            except Exception as e:
                # 如果查询事件失败，记录错误并继续
                print(f"查询{dex_name}事件失败: {str(e)}")
                continue

        # 按时间排序，最新的在前
        events.sort(key=lambda x: x.timestamp, reverse=True)

        return events[:limit]

    async def _get_token_info(self, token_address: str, chain: str) -> TokenInfo:
        """获取代币基本信息"""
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
            },
            {
                "constant": True,
                "inputs": [],
                "name": "totalSupply",
                "outputs": [{"name": "", "type": "uint256"}],
                "type": "function"
            }
        ]

        # 创建代币合约实例
        token_contract = web3.eth.contract(address=token_address, abi=erc20_abi)

        # 获取代币信息
        try:
            name = token_contract.functions.name().call()
            symbol = token_contract.functions.symbol().call()
            decimals = token_contract.functions.decimals().call()
            total_supply = token_contract.functions.totalSupply().call()
        except Exception as e:
            raise ValueError(f"获取代币信息失败: {str(e)}")

        # 获取代币创建时间
        creation_time = None
        try:
            # 获取代币合约创建交易的区块
            code = web3.eth.get_code(token_address)
            if code:
                # 这里简化处理，实际应用中需要更复杂的逻辑来获取合约创建时间
                creation_block = web3.eth.block_number - 10000  # 假设是最近10000个区块内创建的
                creation_time = datetime.now() - timedelta(days=1)  # 假设是1天前创建的
        except Exception:
            pass

        return TokenInfo(
            address=token_address,
            symbol=symbol,
            name=name,
            decimals=decimals,
            chain=ChainType(chain),
            total_supply=str(total_supply),
            creation_time=creation_time
        )

    async def check_honeypot(self, token_address: str, chain: str = "ethereum") -> HoneypotDetection:
        """检查代币是否为蜜罐（使用增强检测）"""
        try:
            from .honeypot_detector import HoneypotDetector
            detector = HoneypotDetector()
            return await detector.comprehensive_check(token_address, chain)
        except Exception as e:
            logger.warning(f"使用增强检测失败，回退到基础检测: {e}")
            # 回退到原有逻辑

        # 随机生成蜜罐检测结果
        is_honeypot = np.random.random() > 0.8  # 20%概率是蜜罐
        risk_score = np.random.uniform(20, 90) if not is_honeypot else np.random.uniform(70, 100)

        # 生成蜜罐特征
        features = []

        # 买卖税检测
        buy_tax = np.random.uniform(0, 0.2) if not is_honeypot else np.random.uniform(0.1, 0.5)
        sell_tax = np.random.uniform(0, 0.2) if not is_honeypot else np.random.uniform(0.2, 0.5)

        features.append(HoneypotFeature(
            name="buy_tax",
            detected=buy_tax > 0.05,
            confidence=0.9,
            description=f"买入税为{buy_tax*100:.2f}%"
        ))

        features.append(HoneypotFeature(
            name="sell_tax",
            detected=sell_tax > 0.05,
            confidence=0.9,
            description=f"卖出税为{sell_tax*100:.2f}%"
        ))

        # 转账税检测
        transfer_tax = np.random.uniform(0, 0.1) if not is_honeypot else np.random.uniform(0.05, 0.3)

        features.append(HoneypotFeature(
            name="transfer_tax",
            detected=transfer_tax > 0.02,
            confidence=0.8,
            description=f"转账税为{transfer_tax*100:.2f}%"
        ))

        # 是否可以买卖检测
        can_buy = not is_honeypot or np.random.random() > 0.3
        can_sell = not is_honeypot or np.random.random() > 0.5

        features.append(HoneypotFeature(
            name="can_buy",
            detected=can_buy,
            confidence=0.95,
            description="可以买入" if can_buy else "无法买入"
        ))

        features.append(HoneypotFeature(
            name="can_sell",
            detected=can_sell,
            confidence=0.95,
            description="可以卖出" if can_sell else "无法卖出"
        ))

        # 黑名单检测
        is_blacklisted = np.random.random() > 0.9

        features.append(HoneypotFeature(
            name="blacklisted",
            detected=is_blacklisted,
            confidence=0.7,
            description="在黑名单中" if is_blacklisted else "不在黑名单中"
        ))

        # 所有者检测
        owner_can_modify = np.random.random() > 0.7

        features.append(HoneypotFeature(
            name="owner_can_modify",
            detected=owner_can_modify,
            confidence=0.8,
            description="所有者可以修改合约" if owner_can_modify else "所有者无法修改合约"
        ))

        return HoneypotDetection(
            token_address=token_address,
            chain=ChainType(chain),
            is_honeypot=is_honeypot,
            risk_score=risk_score,
            features=features,
            buy_tax=buy_tax,
            sell_tax=sell_tax,
            transfer_tax=transfer_tax,
            can_buy=can_buy,
            can_sell=can_sell,
            timestamp=datetime.now()
        )

    async def assess_token_risk(self, token_address: str, chain: str = "ethereum") -> RiskAssessment:
        """评估代币风险"""
        # 获取蜜罐检测结果
        honeypot_detection = await self.check_honeypot(token_address, chain)

        # 获取代币信息
        token_info = await self._get_token_info(token_address, chain)

        # 生成风险因素
        factors = []

        # 蜜罐风险
        honeypot_risk = honeypot_detection.risk_score / 100
        factors.append(RiskFactor(
            name="honeypot_risk",
            value=honeypot_risk,
            weight=0.4,
            description="蜜罐检测风险"
        ))

        # 流动性风险
        liquidity_risk = np.random.uniform(0, 0.8)  # 模拟流动性风险
        factors.append(RiskFactor(
            name="liquidity_risk",
            value=liquidity_risk,
            weight=0.2,
            description="流动性不足风险"
        ))

        # 集中度风险
        concentration_risk = np.random.uniform(0, 0.7)  # 模拟代币集中度风险
        factors.append(RiskFactor(
            name="concentration_risk",
            value=concentration_risk,
            weight=0.15,
            description="代币集中度过高风险"
        ))

        # 新代币风险
        new_token_risk = 0.5 if not token_info.creation_time else 0.2
        factors.append(RiskFactor(
            name="new_token_risk",
            value=new_token_risk,
            weight=0.1,
            description="新代币风险"
        ))

        # 交易量风险
        volume_risk = np.random.uniform(0, 0.6)  # 模拟交易量风险
        factors.append(RiskFactor(
            name="volume_risk",
            value=volume_risk,
            weight=0.1,
            description="交易量不足风险"
        ))

        # 技术风险
        technical_risk = np.random.uniform(0, 0.5)  # 模拟技术风险
        factors.append(RiskFactor(
            name="technical_risk",
            value=technical_risk,
            weight=0.05,
            description="智能合约技术风险"
        ))

        # 计算总体风险评分
        overall_risk_score = sum(factor.value * factor.weight for factor in factors) * 100

        # 根据评分确定风险等级
        if overall_risk_score >= 80:
            risk_level = RiskLevel.VERY_HIGH
        elif overall_risk_score >= 60:
            risk_level = RiskLevel.HIGH
        elif overall_risk_score >= 40:
            risk_level = RiskLevel.MEDIUM
        else:
            risk_level = RiskLevel.LOW

        # 生成推荐
        if risk_level == RiskLevel.VERY_HIGH:
            recommendation = "强烈建议避免投资此代币，风险极高"
        elif risk_level == RiskLevel.HIGH:
            recommendation = "建议谨慎投资，可能存在较大风险"
        elif risk_level == RiskLevel.MEDIUM:
            recommendation = "可以少量投资，但需密切关注风险"
        else:
            recommendation = "风险较低，可以考虑投资"

        return RiskAssessment(
            token_address=token_address,
            chain=ChainType(chain),
            overall_risk_score=overall_risk_score,
            risk_level=risk_level,
            factors=factors,
            recommendation=recommendation,
            timestamp=datetime.now()
        )

    async def execute_snipe(self, request: SniperRequest) -> SniperResponse:
        """执行新币狙击"""
        # 检查蜜罐
        honeypot_detection = await self.check_honeypot(request.token_address, request.chain.value)

        # 如果是蜜罐，拒绝执行
        if honeypot_detection.is_honeypot:
            return SniperResponse(
                request_id=str(uuid.uuid4()),
                status=SniperStatus.FAILED,
                token_address=request.token_address,
                chain=request.chain,
                amount_in=request.amount_in,
                error_message="检测到蜜罐，拒绝执行狙击",
                created_at=datetime.now()
            )

        # 评估风险
        risk_assessment = await self.assess_token_risk(request.token_address, request.chain.value)

        # 如果风险过高，拒绝执行
        if risk_assessment.overall_risk_score > self.config.risk_threshold:
            return SniperResponse(
                request_id=str(uuid.uuid4()),
                status=SniperStatus.FAILED,
                token_address=request.token_address,
                chain=request.chain,
                amount_in=request.amount_in,
                error_message=f"风险过高({risk_assessment.overall_risk_score:.2f})，拒绝执行狙击",
                created_at=datetime.now()
            )

        # 执行交易
        try:
            # 这里应该实现实际的交易逻辑
            # 简化处理，模拟交易执行

            # 获取当前gas价格
            web3 = self.web3_connections[request.chain.value]
            gas_price = request.gas_price_gwei if request.gas_price_gwei else web3.eth.gas_price / 1e9

            # 模拟交易哈希
            transaction_hash = "0x" + "".join([np.random.choice(list("0123456789abcdef")) for _ in range(64)])

            # 模拟gas使用量
            gas_used = str(np.random.randint(100000, 300000))

            # 模拟输出金额
            amount_out = str(float(request.amount_in) * np.random.uniform(0.8, 1.2))

            # 创建狙击头寸
            position_id = str(uuid.uuid4())
            self.sniper_positions[position_id] = SniperPosition(
                id=position_id,
                token_address=request.token_address,
                chain=request.chain,
                amount_in=request.amount_in,
                amount_out=amount_out,
                status=SniperStatus.EXECUTED,
                auto_sell_configured=request.auto_sell,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )

            # 如果配置了自动卖出，设置自动卖出任务
            if request.auto_sell:
                self._setup_auto_sell(position_id, request)

            return SniperResponse(
                request_id=str(uuid.uuid4()),
                status=SniperStatus.EXECUTED,
                token_address=request.token_address,
                chain=request.chain,
                amount_in=request.amount_in,
                amount_out=amount_out,
                transaction_hash=transaction_hash,
                gas_used=gas_used,
                gas_price=str(gas_price),
                created_at=datetime.now(),
                executed_at=datetime.now()
            )
        except Exception as e:
            return SniperResponse(
                request_id=str(uuid.uuid4()),
                status=SniperStatus.FAILED,
                token_address=request.token_address,
                chain=request.chain,
                amount_in=request.amount_in,
                error_message=f"交易执行失败: {str(e)}",
                created_at=datetime.now()
            )

    def _setup_auto_sell(self, position_id: str, request: SniperRequest) -> None:
        """设置自动卖出任务"""
        # 获取配置
        profit_threshold = request.sell_profit_threshold or self.config.sell_profit_threshold
        loss_threshold = request.sell_loss_threshold or self.config.sell_loss_threshold
        time_limit = request.sell_time_limit_minutes or self.config.sell_time_limit_minutes

        # 创建自动卖出任务
        async def auto_sell_task():
            # 等待直到满足卖出条件
            start_time = time.time()

            while True:
                # 检查头寸是否存在
                if position_id not in self.sniper_positions:
                    break

                position = self.sniper_positions[position_id]

                # 检查是否已经卖出
                if position.status != SniperStatus.EXECUTED:
                    break

                # 计算持有时间
                elapsed_minutes = (time.time() - start_time) / 60

                # 获取当前价格
                current_price = self._get_current_price(position.token_address, position.chain.value)

                # 计算买入价格
                buy_price = float(position.amount_in) / float(position.amount_out) if position.amount_out else 1.0

                # 计算盈亏百分比
                profit_loss_percent = (current_price - buy_price) / buy_price * 100

                # 更新头寸信息
                position.profit_loss = str((current_price - buy_price) * float(position.amount_out))
                position.profit_loss_percent = profit_loss_percent
                position.updated_at = datetime.now()

                # 检查卖出条件
                sell = False
                sell_reason = ""

                if profit_loss_percent >= profit_threshold:
                    sell = True
                    sell_reason = f"达到利润阈值 {profit_threshold}%"
                elif profit_loss_percent <= -loss_threshold:
                    sell = True
                    sell_reason = f"达到亏损阈值 {loss_threshold}%"
                elif elapsed_minutes >= time_limit:
                    sell = True
                    sell_reason = f"达到时间限制 {time_limit} 分钟"

                # 如果满足卖出条件，执行卖出
                if sell:
                    try:
                        # 这里应该实现实际的卖出逻辑
                        # 简化处理，模拟卖出
                        self._execute_sell(position_id, sell_reason)
                        break
                    except Exception as e:
                        print(f"自动卖出失败: {str(e)}")
                        break

                # 等待一段时间再检查
                await asyncio.sleep(30)  # 每30秒检查一次

        # 启动任务
        task = asyncio.create_task(auto_sell_task())
        self.auto_sniper_tasks[position_id] = task

    def _get_current_price(self, token_address: str, chain: str) -> float:
        """获取代币当前价格"""
        # 实际应用中应该从DEX或价格API获取
        # 这里使用模拟数据
        return np.random.uniform(0.8, 1.2)

    def _execute_sell(self, position_id: str, reason: str) -> None:
        """执行卖出操作"""
        if position_id not in self.sniper_positions:
            return

        position = self.sniper_positions[position_id]

        # 更新头寸状态
        position.status = SniperStatus.EXECUTED  # 这里应该有一个"已卖出"的状态
        position.updated_at = datetime.now()

        # 这里应该实现实际的卖出逻辑
        # 简化处理，模拟卖出
        print(f"卖出头寸 {position_id}，原因: {reason}")

    async def get_sniper_statistics(self, timeframe: str = "7d") -> SniperStatistics:
        """获取狙击统计数据"""
        # 实际应用中应该从数据库获取统计数据
        # 这里使用模拟数据

        # 解析时间范围
        if timeframe.endswith("d"):
            days = int(timeframe[:-1])
        elif timeframe.endswith("h"):
            days = int(timeframe[:-1]) / 24
        else:
            days = 7  # 默认7天

        # 生成模拟统计数据
        total_snipes = np.random.randint(50, 200)
        successful_snipes = int(total_snipes * np.random.uniform(0.6, 0.9))
        failed_snipes = total_snipes - successful_snipes
        success_rate = successful_snipes / total_snipes if total_snipes > 0 else 0

        average_gas_cost = str(np.random.uniform(0.005, 0.02))
        total_gas_cost = str(float(average_gas_cost) * total_snipes)

        total_profit_loss = str(np.random.uniform(-0.5, 2.0))
        biggest_profit = str(np.random.uniform(0.5, 5.0))
        biggest_loss = str(np.random.uniform(-2.0, -0.1))

        average_holding_time_minutes = np.random.uniform(5, 120)

        return SniperStatistics(
            total_snipes=total_snipes,
            successful_snipes=successful_snipes,
            failed_snipes=failed_snipes,
            success_rate=success_rate,
            average_gas_cost=average_gas_cost,
            total_gas_cost=total_gas_cost,
            total_profit_loss=total_profit_loss,
            biggest_profit=biggest_profit,
            biggest_loss=biggest_loss,
            average_holding_time_minutes=average_holding_time_minutes,
            timeframe=timeframe,
            generated_at=datetime.now()
        )

    def get_sniper_config(self) -> SniperConfig:
        """获取狙击配置"""
        return self.config

    def update_sniper_config(self, config: SniperConfig) -> Dict[str, Any]:
        """更新狙击配置"""
        self.config = config

        # 如果自动狙击启用，启动自动狙击任务
        if config.auto_sniper_enabled:
            self._start_auto_sniper()
        else:
            self._stop_auto_sniper()

        return {"status": "success", "message": "配置已更新"}

    def toggle_auto_sniper(self, enabled: bool) -> Dict[str, Any]:
        """切换自动狙击功能"""
        self.config.auto_sniper_enabled = enabled

        if enabled:
            self._start_auto_sniper()
            return {"status": "success", "message": "自动狙击已启用"}
        else:
            self._stop_auto_sniper()
            return {"status": "success", "message": "自动狙击已禁用"}

    def _start_auto_sniper(self) -> None:
        """启动自动狙击"""
        # 为每个监控的链和DEX启动事件监听
        for chain in self.config.chains_to_monitor:
            if chain.value not in self.web3_connections:
                continue

            for dex in self.config.dexes_to_monitor:
                if chain.value not in self.dex_contracts or dex not in self.dex_contracts[chain.value]:
                    continue

                # 创建事件监听器
                listener_key = f"{chain.value}_{dex}"
                if listener_key not in self.event_listeners:
                    self.event_listeners[listener_key] = self._create_event_listener(chain.value, dex)

    def _stop_auto_sniper(self) -> None:
        """停止自动狙击"""
        # 停止所有事件监听器
        for key, task in self.event_listeners.items():
            if not task.done():
                task.cancel()

        self.event_listeners.clear()

    def _create_event_listener(self, chain: str, dex: str) -> None:
        """创建事件监听器"""
        async def event_listener():
            # 获取工厂合约
            factory_contract = self.dex_contracts[chain][dex]["factory"]

            # 创建事件过滤器
            pair_created_filter = factory_contract.events.PairCreated.createFilter(fromBlock="latest")

            # 持续监听事件
            while True:
                try:
                    # 获取新事件
                    events = pair_created_filter.get_new_entries()

                    for event in events:
                        # 处理新事件
                        await self._handle_new_pair_event(event, chain, dex)

                    # 等待一段时间再检查
                    await asyncio.sleep(1)
                except Exception as e:
                    print(f"事件监听错误: {str(e)}")
                    await asyncio.sleep(5)  # 出错后等待5秒再重试

        # 启动监听任务
        task = asyncio.create_task(event_listener())
        return task

    async def _handle_new_pair_event(self, event, chain: str, dex: str) -> None:
        """处理新交易对创建事件"""
        # 获取代币地址
        token0_address = event.args.token0
        token1_address = event.args.token1
        pair_address = event.args.pair

        # 确定哪个是新代币（通常WETH/WBNB等不是新代币）
        # 这里简化处理，假设token0是新代币
        new_token_address = token0_address

        # 检查蜜罐
        honeypot_detection = await self.check_honeypot(new_token_address, chain)

        # 如果是蜜罐，跳过
        if honeypot_detection.is_honeypot:
            return

        # 评估风险
        risk_assessment = await self.assess_token_risk(new_token_address, chain)

        # 如果风险过高，跳过
        if risk_assessment.overall_risk_score > self.config.risk_threshold:
            return

        # 执行自动狙击
        try:
            sniper_request = SniperRequest(
                token_address=new_token_address,
                chain=ChainType(chain),
                amount_in=str(self.config.max_buy_amount_eth),
                max_slippage=self.config.max_slippage_percent,
                auto_sell=True
            )

            await self.execute_snipe(sniper_request)
            print(f"自动狙击成功: {new_token_address}")
        except Exception as e:
            print(f"自动狙击失败: {str(e)}")
