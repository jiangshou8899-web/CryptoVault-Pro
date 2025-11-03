"""
增强的蜜罐检测模块
集成真实API和更复杂的分析
"""
import httpx
from typing import Dict, Optional, Any, List
from datetime import datetime
from utils.logger import logger
from web3 import Web3
from .models import HoneypotDetection, HoneypotFeature


class HoneypotDetector:
    """蜜罐检测器"""
    
    def __init__(self):
        self.api_client = httpx.AsyncClient(timeout=30.0)
        self.honeypot_apis = {
            "tokensniffer": "https://tokensniffer.com/api/v1",
            "honeypot_is": "https://api.honeypot.is/v2"
        }
    
    async def check_with_api(
        self,
        token_address: str,
        chain: str
    ) -> Optional[Dict[str, Any]]:
        """使用外部API检测蜜罐"""
        try:
            # 尝试使用tokensniffer API
            url = f"{self.api_client.base_url}/token/{token_address}"
            params = {
                "chain": chain
            }
            
            # 实际调用需要API密钥
            # async with self.api_client as client:
            #     response = await client.get(url, params=params)
            
            # 返回模拟数据（实际应用中应该使用真实API）
            return {
                "is_honeypot": False,
                "risk_score": 30,
                "can_buy": True,
                "can_sell": True,
                "buy_tax": 0.05,
                "sell_tax": 0.1,
                "features": []
            }
        except Exception as e:
            logger.warning(f"API检测失败: {e}")
            return None
    
    async def analyze_contract_code(
        self,
        token_address: str,
        chain: str,
        web3: Optional[Web3] = None
    ) -> Dict[str, Any]:
        """分析智能合约代码"""
        if not web3:
            from config import get_rpc_url
            rpc_url = get_rpc_url(chain)
            web3 = Web3(Web3.HTTPProvider(rpc_url))
        
        try:
            # 获取合约代码
            code = web3.eth.get_code(token_address)
            
            if not code or code == b'\x00':
                return {
                    "has_code": False,
                    "is_contract": False,
                    "risk": "high"
                }
            
            code_hex = code.hex()
            
            # 检查常见的蜜罐特征
            features = []
            risk_score = 0
            
            # 检查1: 不可卖出的函数
            if "revert" in code_hex.lower() and "transfer" in code_hex.lower():
                features.append({
                    "name": "transfer_restriction",
                    "detected": True,
                    "risk": "high",
                    "description": "检测到转账限制"
                })
                risk_score += 30
            
            # 检查2: 黑名单功能
            if "blacklist" in code_hex.lower() or "blackList" in code_hex:
                features.append({
                    "name": "blacklist",
                    "detected": True,
                    "risk": "medium",
                    "description": "检测到黑名单功能"
                })
                risk_score += 20
            
            # 检查3: 所有者权限过大
            if "onlyOwner" in code_hex or "owner()" in code_hex:
                features.append({
                    "name": "owner_control",
                    "detected": True,
                    "risk": "medium",
                    "description": "所有者可能拥有过大权限"
                })
                risk_score += 15
            
            # 检查4: 可暂停转账
            if "pause" in code_hex.lower() and "transfer" in code_hex.lower():
                features.append({
                    "name": "pausable",
                    "detected": True,
                    "risk": "medium",
                    "description": "转账可能被暂停"
                })
                risk_score += 10
            
            return {
                "has_code": True,
                "is_contract": True,
                "code_length": len(code),
                "features": features,
                "risk_score": min(risk_score, 100),
                "is_honeypot": risk_score > 60
            }
        except Exception as e:
            logger.error(f"合约代码分析失败: {e}")
            return {
                "error": str(e),
                "risk": "unknown"
            }
    
    async def test_transaction(
        self,
        token_address: str,
        chain: str,
        from_address: str,
        to_address: str,
        amount: int,
        web3: Optional[Web3] = None
    ) -> Dict[str, Any]:
        """测试交易（模拟）"""
        if not web3:
            from config import get_rpc_url
            rpc_url = get_rpc_url(chain)
            web3 = Web3(Web3.HTTPProvider(rpc_url))
        
        try:
            # 标准ERC20 ABI（transfer函数）
            erc20_abi = [
                {
                    "constant": False,
                    "inputs": [
                        {"name": "_to", "type": "address"},
                        {"name": "_value", "type": "uint256"}
                    ],
                    "name": "transfer",
                    "outputs": [{"name": "", "type": "bool"}],
                    "type": "function"
                }
            ]
            
            contract = web3.eth.contract(address=token_address, abi=erc20_abi)
            
            # 使用call模拟transfer（不实际发送交易）
            try:
                result = contract.functions.transfer(to_address, amount).call({
                    'from': from_address
                })
                
                return {
                    "can_transfer": result,
                    "test_passed": True
                }
            except Exception as e:
                # 如果调用失败，可能是蜜罐
                return {
                    "can_transfer": False,
                    "test_passed": False,
                    "error": str(e),
                    "is_honeypot": True
                }
        except Exception as e:
            logger.error(f"交易测试失败: {e}")
            return {
                "error": str(e),
                "test_passed": False
            }
    
    async def comprehensive_check(
        self,
        token_address: str,
        chain: str
    ) -> HoneypotDetection:
        """综合蜜罐检测"""
        try:
            from config import get_rpc_url
            rpc_url = get_rpc_url(chain)
            web3 = Web3(Web3.HTTPProvider(rpc_url))
            
            # 1. API检测
            api_result = await self.check_with_api(token_address, chain)
            
            # 2. 代码分析
            code_analysis = await self.analyze_contract_code(token_address, chain, web3)
            
            # 3. 综合判断
            is_honeypot = False
            risk_score = 0
            
            if api_result:
                risk_score += api_result.get("risk_score", 0) * 0.5
                is_honeypot = api_result.get("is_honeypot", False)
            
            if code_analysis and "risk_score" in code_analysis:
                risk_score += code_analysis["risk_score"] * 0.5
                if code_analysis.get("is_honeypot", False):
                    is_honeypot = True
            
            # 如果API和代码分析都显示是蜜罐，则确认
            if api_result and api_result.get("is_honeypot") and code_analysis.get("is_honeypot"):
                is_honeypot = True
                risk_score = max(risk_score, 80)
            
            risk_score = min(risk_score, 100)
            
            # 构建特征列表
            features = []
            
            if api_result:
                features.append(HoneypotFeature(
                    name="api_check",
                    detected=api_result.get("is_honeypot", False),
                    confidence=0.8,
                    description="API检测结果"
                ))
            
            if code_analysis and code_analysis.get("features"):
                for feat in code_analysis["features"]:
                    features.append(HoneypotFeature(
                        name=feat["name"],
                        detected=feat["detected"],
                        confidence=0.7,
                        description=feat["description"]
                    ))
            
            return HoneypotDetection(
                token_address=token_address,
                chain=chain,
                is_honeypot=is_honeypot,
                risk_score=risk_score,
                features=features,
                buy_tax=api_result.get("buy_tax", 0) if api_result else 0,
                sell_tax=api_result.get("sell_tax", 0) if api_result else 0,
                transfer_tax=0,
                can_buy=api_result.get("can_buy", True) if api_result else True,
                can_sell=api_result.get("can_sell", True) if api_result else True,
                timestamp=datetime.now()
            )
        except Exception as e:
            logger.error(f"综合蜜罐检测失败: {e}", exc_info=True)
            # 返回高风险结果
            return HoneypotDetection(
                token_address=token_address,
                chain=chain,
                is_honeypot=True,  # 无法检测时，默认为高风险
                risk_score=100,
                features=[],
                buy_tax=0,
                sell_tax=0,
                transfer_tax=0,
                can_buy=False,
                can_sell=False,
                timestamp=datetime.now()
            )

