from sqlalchemy.orm import Session
from sqlalchemy import and_
from contextlib import contextmanager
import hashlib
import hmac
from typing import Dict, Any, Optional
from decimal import Decimal
from app.models.blockchain import Transaction, Wallet, TransactionStatus
from app.utils.logger import logger

class AtomicTransactionManager:
    """原子交易管理器"""
    
    def __init__(self, db: Session):
        self.db = db
    
    @contextmanager
    def atomic_transaction(self):
        """
        原子交易上下文管理器
        确保交易要么全部成功，要么全部回滚
        """
        try:
            yield self.db
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            logger.error(f"原子交易失败，已回滚: {str(e)}")
            raise

class FreezeMechanism:
    """冻结机制"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def freeze_funds(self, wallet_id: int, amount: Decimal) -> bool:
        """
        冻结资金
        
        Args:
            wallet_id: 钱包ID
            amount: 冻结金额
            
        Returns:
            bool: 是否成功冻结
        """
        try:
            wallet = self.db.query(Wallet).filter(Wallet.id == wallet_id).first()
            
            if not wallet:
                logger.error(f"钱包未找到: wallet_id={wallet_id}")
                return False
            
            # 检查可用余额
            available_balance = (wallet.balance or Decimal('0')) - (wallet.frozen_balance or Decimal('0'))
            if available_balance < amount:
                logger.error(f"可用余额不足: 可用={available_balance}, 需要={amount}")
                return False
            
            # 冻结资金
            wallet.frozen_balance = (wallet.frozen_balance or Decimal('0')) + amount
            
            self.db.commit()
            logger.info(f"成功冻结资金: wallet_id={wallet_id}, amount={amount}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"冻结资金失败: {str(e)}")
            return False
    
    def unfreeze_funds(self, wallet_id: int, amount: Decimal) -> bool:
        """
        解冻资金
        
        Args:
            wallet_id: 钱包ID
            amount: 解冻金额
            
        Returns:
            bool: 是否成功解冻
        """
        try:
            wallet = self.db.query(Wallet).filter(Wallet.id == wallet_id).first()
            
            if not wallet:
                logger.error(f"钱包未找到: wallet_id={wallet_id}")
                return False
            
            # 检查冻结余额
            frozen_balance = wallet.frozen_balance or Decimal('0')
            if frozen_balance < amount:
                logger.error(f"冻结余额不足: 冻结={frozen_balance}, 需要={amount}")
                return False
            
            # 解冻资金
            wallet.frozen_balance = frozen_balance - amount
            
            self.db.commit()
            logger.info(f"成功解冻资金: wallet_id={wallet_id}, amount={amount}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"解冻资金失败: {str(e)}")
            return False

class AuditLogger:
    """审计日志记录器"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def log_transaction(self, transaction_id: int, action: str, details: Dict[str, Any]):
        """
        记录交易审计日志
        
        Args:
            transaction_id: 交易ID
            action: 操作类型
            details: 详细信息
        """
        from app.models.blockchain import AuditLog
        import json
        
        try:
            audit_log = AuditLog(
                action=f"transaction_{action}",
                table_name="transactions",
                record_id=transaction_id,
                new_values=json.dumps(details, default=str)
            )
            
            self.db.add(audit_log)
            self.db.commit()
            logger.info(f"记录交易审计日志: transaction_id={transaction_id}, action={action}")
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"记录审计日志失败: {str(e)}")

class AnomalyDetector:
    """异常检测器"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def detect_large_transaction(self, amount: Decimal, threshold: Decimal = Decimal('10000')) -> bool:
        """
        检测大额交易
        
        Args:
            amount: 交易金额
            threshold: 阈值
            
        Returns:
            bool: 是否为大额交易
        """
        return amount > threshold
    
    def detect_frequent_transactions(self, user_id: int, time_window_minutes: int = 60) -> bool:
        """
        检测频繁交易
        
        Args:
            user_id: 用户ID
            time_window_minutes: 时间窗口（分钟）
            
        Returns:
            bool: 是否为频繁交易
        """
        from sqlalchemy import func
        from datetime import datetime, timedelta
        
        time_threshold = datetime.utcnow() - timedelta(minutes=time_window_minutes)
        
        transaction_count = self.db.query(func.count(Transaction.id)).filter(
            and_(
                Transaction.user_id == user_id,
                Transaction.created_at >= time_threshold
            )
        ).scalar()
        
        # 如果在时间窗口内超过10笔交易，视为频繁交易
        return transaction_count > 10
    
    def detect_suspicious_address(self, address: str) -> bool:
        """
        检测可疑地址
        
        Args:
            address: 地址
            
        Returns:
            bool: 是否为可疑地址
        """
        # 在实际实现中，这里应该查询黑名单数据库
        # 为简化示例，我们返回False
        suspicious_addresses = set()  # 这应该从数据库或外部服务获取
        return address in suspicious_addresses
    
    def analyze_transaction_pattern(self, transaction: Transaction) -> Dict[str, Any]:
        """
        分析交易模式
        
        Args:
            transaction: 交易对象
            
        Returns:
            Dict: 分析结果
        """
        analysis = {
            'is_large': self.detect_large_transaction(transaction.amount),
            'is_frequent': self.detect_frequent_transactions(transaction.user_id),
            'is_suspicious_address': self.detect_suspicious_address(transaction.to_address or ''),
            'risk_score': 0
        }
        
        # 计算风险评分
        risk_score = 0
        if analysis['is_large']:
            risk_score += 30
        if analysis['is_frequent']:
            risk_score += 20
        if analysis['is_suspicious_address']:
            risk_score += 50
            
        analysis['risk_score'] = risk_score
        analysis['is_high_risk'] = risk_score > 50
        
        return analysis

class TransactionValidator:
    """交易验证器"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def validate_tx_hash(self, tx_hash: str) -> bool:
        """
        验证交易哈希格式
        
        Args:
            tx_hash: 交易哈希
            
        Returns:
            bool: 是否有效
        """
        if not tx_hash:
            return False
        
        # 检查是否为十六进制字符串且长度正确（以太坊交易哈希为66字符，包括0x前缀）
        if tx_hash.startswith('0x') and len(tx_hash) == 66:
            try:
                int(tx_hash[2:], 16)
                return True
            except ValueError:
                return False
        return False
    
    def check_duplicate_transaction(self, tx_hash: str) -> bool:
        """
        检查重复交易
        
        Args:
            tx_hash: 交易哈希
            
        Returns:
            bool: 是否为重复交易
        """
        existing_tx = self.db.query(Transaction).filter(Transaction.tx_hash == tx_hash).first()
        return existing_tx is not None
    
    def validate_amount(self, amount: Decimal) -> bool:
        """
        验证金额
        
        Args:
            amount: 金额
            
        Returns:
            bool: 是否有效
        """
        return amount > 0 and amount <= Decimal('1000000000')  # 限制最大金额

# 安全工具函数
def generate_signature(data: str, secret_key: str) -> str:
    """
    生成HMAC签名
    
    Args:
        data: 数据
        secret_key: 密钥
        
    Returns:
        str: 签名
    """
    return hmac.new(secret_key.encode(), data.encode(), hashlib.sha256).hexdigest()

def verify_signature(data: str, signature: str, secret_key: str) -> bool:
    """
    验证HMAC签名
    
    Args:
        data: 数据
        signature: 签名
        secret_key: 密钥
        
    Returns:
        bool: 是否验证通过
    """
    expected_signature = generate_signature(data, secret_key)
    return hmac.compare_digest(signature, expected_signature)