"""
数据透明度引擎 - 核心竞争力功能
实现完整的推荐数据溯源、事后对比和准确度追踪
"""
import json
import hashlib
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
import httpx

from utils.logger import logger
from config import get_settings


class DataSource(str, Enum):
    """数据来源类型"""
    RPC_NODE = "rpc_node"
    BLOCK_EXPLORER = "block_explorer"
    DEX_API = "dex_api"
    SUBGRAPH = "subgraph"
    EXTERNAL_API = "external_api"


class VerificationStatus(str, Enum):
    """验证状态"""
    PENDING = "pending"
    VERIFIED = "verified"
    FAILED = "failed"
    DISPUTED = "disputed"


@dataclass
class DataSnapshot:
    """数据快照"""
    timestamp: datetime
    source: DataSource
    source_url: str
    raw_data: Dict[str, Any]
    data_hash: str
    block_number: Optional[int] = None
    transaction_hash: Optional[str] = None


@dataclass
class RecommendationRecord:
    """推荐记录"""
    recommendation_id: str
    token_address: str
    chain: str
    recommendation_type: str  # "BUY", "SELL", "HOLD"
    score: float
    reasoning: List[str]
    timestamp: datetime
    predicted_price: Optional[float] = None
    target_price: Optional[float] = None
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    data_sources: List[DataSnapshot] = None
    calculation_process: Dict[str, Any] = None


@dataclass
class PriceComparison:
    """价格对比（事后验证）"""
    recommendation_id: str
    recommended_price: float
    current_price: float
    price_change_percent: float
    time_elapsed_hours: float
    status: str  # "PROFIT", "LOSS", "BREAK_EVEN"


@dataclass
class AccuracyRecord:
    """准确度记录"""
    recommendation_id: str
    predicted_outcome: str
    actual_outcome: str
    accuracy_score: float  # 0-100
    timeframes: Dict[str, PriceComparison]  # 1h, 24h, 7d, 30d
    verification_status: VerificationStatus


class TransparencyEngine:
    """数据透明度引擎"""
    
    def __init__(self):
        self.settings = get_settings()
        self.recommendations_db = {}  # 实际应用中应使用数据库
        self.accuracy_tracking = {}
        self.block_explorers = self._init_block_explorers()
    
    def _init_block_explorers(self) -> Dict[str, Dict[str, str]]:
        """初始化区块浏览器配置"""
        return {
            "ethereum": {
                "api": "https://api.etherscan.io/api",
                "explorer": "https://etherscan.io",
                "api_key": self.settings.INFURA_API_KEY or ""  # 实际应从配置获取
            },
            "bsc": {
                "api": "https://api.bscscan.com/api",
                "explorer": "https://bscscan.com",
                "api_key": ""
            },
            "polygon": {
                "api": "https://api.polygonscan.com/api",
                "explorer": "https://polygonscan.com",
                "api_key": ""
            },
            "solana": {
                "api": "https://api.solscan.io",
                "explorer": "https://solscan.io",
                "api_key": ""
            }
        }
    
    def create_recommendation_record(
        self,
        token_address: str,
        chain: str,
        recommendation_type: str,
        score: float,
        reasoning: List[str],
        technical_indicators: Dict[str, Any],
        contract_analysis: Dict[str, Any],
        market_sentiment: Dict[str, Any],
        predicted_price: Optional[float] = None,
        target_price: Optional[float] = None,
        stop_loss: Optional[float] = None,
        take_profit: Optional[float] = None
    ) -> RecommendationRecord:
        """创建完整的推荐记录，包含所有数据溯源"""
        recommendation_id = self._generate_recommendation_id(
            token_address, chain, datetime.now()
        )
        
        # 收集所有数据源快照
        data_sources = []
        
        # 1. RPC节点数据
        rpc_snapshot = self._capture_rpc_snapshot(token_address, chain)
        if rpc_snapshot:
            data_sources.append(rpc_snapshot)
        
        # 2. 区块浏览器数据
        explorer_snapshot = self._capture_explorer_snapshot(token_address, chain)
        if explorer_snapshot:
            data_sources.append(explorer_snapshot)
        
        # 3. DEX数据
        dex_snapshot = self._capture_dex_snapshot(token_address, chain)
        if dex_snapshot:
            data_sources.append(dex_snapshot)
        
        # 构建计算过程
        calculation_process = {
            "technical_analysis": {
                "indicators": technical_indicators,
                "weight": 0.35,
                "contribution_to_score": technical_indicators.get("score", 0) * 0.35
            },
            "contract_security": {
                "analysis": contract_analysis,
                "weight": 0.35,
                "contribution_to_score": contract_analysis.get("score", 0) * 0.35
            },
            "market_sentiment": {
                "data": market_sentiment,
                "weight": 0.30,
                "contribution_to_score": market_sentiment.get("score", 0) * 0.30
            },
            "final_score_formula": "technical_score * 0.35 + security_score * 0.35 + sentiment_score * 0.30",
            "final_score": score
        }
        
        record = RecommendationRecord(
            recommendation_id=recommendation_id,
            token_address=token_address,
            chain=chain,
            recommendation_type=recommendation_type,
            score=score,
            reasoning=reasoning,
            timestamp=datetime.now(),
            predicted_price=predicted_price,
            target_price=target_price,
            stop_loss=stop_loss,
            take_profit=take_profit,
            data_sources=data_sources,
            calculation_process=calculation_process
        )
        
        # 保存记录
        self.recommendations_db[recommendation_id] = record
        
        logger.info(f"创建推荐记录: {recommendation_id}, 评分: {score}")
        
        return record
    
    def _generate_recommendation_id(self, token_address: str, chain: str, timestamp: datetime) -> str:
        """生成推荐ID"""
        data = f"{token_address}_{chain}_{timestamp.isoformat()}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]
    
    def _capture_rpc_snapshot(self, token_address: str, chain: str) -> Optional[DataSnapshot]:
        """捕获RPC节点数据快照"""
        try:
            from config import get_rpc_url
            rpc_url = get_rpc_url(chain)
            
            # 实际应用中应该调用RPC获取数据
            # 这里简化处理
            raw_data = {
                "chain": chain,
                "token_address": token_address,
                "rpc_url": rpc_url,
                "timestamp": datetime.now().isoformat()
            }
            
            data_json = json.dumps(raw_data, sort_keys=True)
            data_hash = hashlib.sha256(data_json.encode()).hexdigest()
            
            return DataSnapshot(
                timestamp=datetime.now(),
                source=DataSource.RPC_NODE,
                source_url=rpc_url,
                raw_data=raw_data,
                data_hash=data_hash
            )
        except Exception as e:
            logger.error(f"捕获RPC快照失败: {e}")
            return None
    
    def _capture_explorer_snapshot(self, token_address: str, chain: str) -> Optional[DataSnapshot]:
        """捕获区块浏览器数据快照"""
        if chain not in self.block_explorers:
            return None
        
        try:
            explorer_config = self.block_explorers[chain]
            
            # 实际应用中应该调用区块浏览器API
            # 这里简化处理
            raw_data = {
                "chain": chain,
                "token_address": token_address,
                "explorer_api": explorer_config["api"],
                "explorer_url": f"{explorer_config['explorer']}/token/{token_address}",
                "timestamp": datetime.now().isoformat()
            }
            
            data_json = json.dumps(raw_data, sort_keys=True)
            data_hash = hashlib.sha256(data_json.encode()).hexdigest()
            
            return DataSnapshot(
                timestamp=datetime.now(),
                source=DataSource.BLOCK_EXPLORER,
                source_url=raw_data["explorer_url"],
                raw_data=raw_data,
                data_hash=data_hash
            )
        except Exception as e:
            logger.error(f"捕获区块浏览器快照失败: {e}")
            return None
    
    def _capture_dex_snapshot(self, token_address: str, chain: str) -> Optional[DataSnapshot]:
        """捕获DEX数据快照"""
        try:
            # 实际应用中应该从DEX API获取数据
            raw_data = {
                "chain": chain,
                "token_address": token_address,
                "dex_data_source": "Uniswap V3 + PancakeSwap",
                "timestamp": datetime.now().isoformat()
            }
            
            data_json = json.dumps(raw_data, sort_keys=True)
            data_hash = hashlib.sha256(data_json.encode()).hexdigest()
            
            return DataSnapshot(
                timestamp=datetime.now(),
                source=DataSource.DEX_API,
                source_url="https://uniswap.org",
                raw_data=raw_data,
                data_hash=data_hash
            )
        except Exception as e:
            logger.error(f"捕获DEX快照失败: {e}")
            return None
    
    def verify_recommendation_accuracy(
        self,
        recommendation_id: str,
        current_price: float,
        timeframes: List[str] = None
    ) -> AccuracyRecord:
        """验证推荐准确度"""
        if recommendation_id not in self.recommendations_db:
            raise ValueError(f"推荐记录不存在: {recommendation_id}")
        
        record = self.recommendations_db[recommendation_id]
        
        if timeframes is None:
            timeframes = ["1h", "24h", "7d", "30d"]
        
        recommended_price = record.predicted_price or 0.0
        price_comparisons = {}
        
        # 计算各个时间段的对比
        for timeframe in timeframes:
            hours = self._timeframe_to_hours(timeframe)
            elapsed = (datetime.now() - record.timestamp).total_seconds() / 3600
            
            if elapsed >= hours:
                price_change = ((current_price - recommended_price) / recommended_price) * 100
                
                if record.recommendation_type == "BUY":
                    if price_change > 0:
                        status = "PROFIT"
                    elif price_change < -5:  # 止损触发
                        status = "LOSS"
                    else:
                        status = "BREAK_EVEN"
                else:
                    if price_change < 0:
                        status = "PROFIT"
                    elif price_change > 5:
                        status = "LOSS"
                    else:
                        status = "BREAK_EVEN"
                
                comparison = PriceComparison(
                    recommendation_id=recommendation_id,
                    recommended_price=recommended_price,
                    current_price=current_price,
                    price_change_percent=price_change,
                    time_elapsed_hours=elapsed,
                    status=status
                )
                price_comparisons[timeframe] = comparison
        
        # 计算准确度评分
        if price_comparisons:
            accuracy_score = self._calculate_accuracy_score(
                record.recommendation_type,
                price_comparisons
            )
        else:
            accuracy_score = 0.0
        
        accuracy_record = AccuracyRecord(
            recommendation_id=recommendation_id,
            predicted_outcome=record.recommendation_type,
            actual_outcome=self._determine_actual_outcome(price_comparisons),
            accuracy_score=accuracy_score,
            timeframes=price_comparisons,
            verification_status=VerificationStatus.VERIFIED if accuracy_score > 70 else VerificationStatus.FAILED
        )
        
        # 保存准确度记录
        self.accuracy_tracking[recommendation_id] = accuracy_record
        
        logger.info(f"推荐准确度验证: {recommendation_id}, 得分: {accuracy_score:.2f}")
        
        return accuracy_record
    
    def _timeframe_to_hours(self, timeframe: str) -> float:
        """时间范围转换为小时"""
        if timeframe.endswith("h"):
            return float(timeframe[:-1])
        elif timeframe.endswith("d"):
            return float(timeframe[:-1]) * 24
        return 1.0
    
    def _calculate_accuracy_score(
        self,
        recommendation_type: str,
        price_comparisons: Dict[str, PriceComparison]
    ) -> float:
        """计算准确度评分"""
        if not price_comparisons:
            return 0.0
        
        scores = []
        weights = {"1h": 0.1, "24h": 0.3, "7d": 0.4, "30d": 0.2}
        
        for timeframe, comparison in price_comparisons.items():
            weight = weights.get(timeframe, 0.25)
            
            if comparison.status == "PROFIT":
                score = 100
            elif comparison.status == "BREAK_EVEN":
                score = 50
            else:
                # 根据亏损幅度扣分
                loss_penalty = min(abs(comparison.price_change_percent) * 2, 100)
                score = max(0, 100 - loss_penalty)
            
            scores.append(score * weight)
        
        return sum(scores)
    
    def _determine_actual_outcome(self, price_comparisons: Dict[str, PriceComparison]) -> str:
        """确定实际结果"""
        if not price_comparisons:
            return "PENDING"
        
        # 使用7天数据作为主要判断
        if "7d" in price_comparisons:
            comparison = price_comparisons["7d"]
            if comparison.status == "PROFIT":
                return "PROFIT"
            elif comparison.status == "LOSS":
                return "LOSS"
        
        return "BREAK_EVEN"
    
    def get_recommendation_leaderboard(
        self,
        timeframe: str = "30d",
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """获取推荐准确度排行榜"""
        cutoff_date = datetime.now() - timedelta(days=30)
        
        leaderboard = []
        
        for rec_id, accuracy in self.accuracy_tracking.items():
            if rec_id not in self.recommendations_db:
                continue
            
            record = self.recommendations_db[rec_id]
            
            if record.timestamp < cutoff_date:
                continue
            
            leaderboard.append({
                "recommendation_id": rec_id,
                "token_address": record.token_address,
                "chain": record.chain,
                "score": record.score,
                "accuracy_score": accuracy.accuracy_score,
                "predicted_outcome": accuracy.predicted_outcome,
                "actual_outcome": accuracy.actual_outcome,
                "price_change_7d": accuracy.timeframes.get("7d", {}).price_change_percent if "7d" in accuracy.timeframes else 0,
                "timestamp": record.timestamp.isoformat()
            })
        
        # 按准确度评分排序
        leaderboard.sort(key=lambda x: x["accuracy_score"], reverse=True)
        
        return leaderboard[:limit]
    
    def get_recommendation_details(self, recommendation_id: str) -> Dict[str, Any]:
        """获取推荐详细信息（包含完整溯源数据）"""
        if recommendation_id not in self.recommendations_db:
            raise ValueError(f"推荐记录不存在: {recommendation_id}")
        
        record = self.recommendations_db[recommendation_id]
        accuracy = self.accuracy_tracking.get(recommendation_id)
        
        result = {
            "recommendation_id": recommendation_id,
            "token_address": record.token_address,
            "chain": record.chain,
            "recommendation_type": record.recommendation_type,
            "score": record.score,
            "reasoning": record.reasoning,
            "timestamp": record.timestamp.isoformat(),
            "predicted_price": record.predicted_price,
            "target_price": record.target_price,
            "stop_loss": record.stop_loss,
            "take_profit": record.take_profit,
            "data_sources": [
                {
                    "source": source.source.value,
                    "source_url": source.source_url,
                    "timestamp": source.timestamp.isoformat(),
                    "data_hash": source.data_hash,
                    "block_number": source.block_number,
                    "transaction_hash": source.transaction_hash
                }
                for source in (record.data_sources or [])
            ],
            "calculation_process": record.calculation_process,
            "accuracy": {
                "accuracy_score": accuracy.accuracy_score if accuracy else None,
                "verification_status": accuracy.verification_status.value if accuracy else "PENDING",
                "timeframes": {
                    tf: {
                        "recommended_price": comp.recommended_price,
                        "current_price": comp.current_price,
                        "price_change_percent": comp.price_change_percent,
                        "status": comp.status
                    }
                    for tf, comp in (accuracy.timeframes.items() if accuracy else {})
                }
            } if accuracy else None
        }
        
        return result





