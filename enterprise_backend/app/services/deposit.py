from sqlalchemy.orm import Session
from sqlalchemy import and_
from decimal import Decimal
from typing import List, Optional
from app.models.blockchain import Transaction, Wallet, TransactionStatus, TransactionType
from app.utils.logger import logger
from app.utils.security import SecurityManager
import json

class DepositService:
    """存款服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def process_deposit(self, tx_hash: str, from_address: str, to_address: str, 
                       amount: Decimal, blockchain: str, fee: Decimal = Decimal('0')) -> bool:
        """
        处理存款交易
        
        Args:
            tx_hash: 交易哈希
            from_address: 发送方地址
            to_address: 接收方地址
            amount: 金额
            blockchain: 区块链类型
            fee: 交易费用
            
        Returns:
            bool: 处理是否成功
        """
        try:
            # 检查交易是否已存在
            existing_tx = self.db.query(Transaction).filter(
                Transaction.tx_hash == tx_hash
            ).first()
            
            if existing_tx:
                logger.info(f"交易 {tx_hash} 已存在")
                return True
            
            # 查找接收方钱包
            wallet = self.db.query(Wallet).filter(
                Wallet.address == to_address,
                Wallet.blockchain == blockchain
            ).first()
            
            if not wallet:
                logger.warning(f"未找到接收方钱包: {to_address}")
                return False
            
            # 创建交易记录
            transaction = Transaction(
                user_id=wallet.user_id,
                wallet_id=wallet.id,
                tx_hash=tx_hash,
                from_address=from_address,
                to_address=to_address,
                amount=amount,
                fee=fee,
                transaction_type=TransactionType.DEPOSIT,
                status=TransactionStatus.PENDING,
                blockchain=blockchain
            )
            
            self.db.add(transaction)
            self.db.flush()
            
            # 更新钱包余额
            wallet.balance = (wallet.balance or Decimal('0')) + amount
            
            # 更新交易状态为已确认
            transaction.status = TransactionStatus.CONFIRMED
            transaction.processed_at = transaction.updated_at
            transaction.confirmed_at = transaction.updated_at
            
            # 记录审计日志
            self._log_audit(wallet.user_id, "deposit_processed", "transactions", transaction.id, 
                          None, {
                              "tx_hash": tx_hash,
                              "amount": str(amount),
                              "balance_before": str(wallet.balance - amount),
                              "balance_after": str(wallet.balance)
                          })
            
            self.db.commit()
            logger.info(f"存款处理成功: {tx_hash}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"处理存款失败: {str(e)}")
            return False
    
    def validate_transaction(self, tx_hash: str, blockchain: str) -> Optional[dict]:
        """
        验证区块链交易
        
        Args:
            tx_hash: 交易哈希
            blockchain: 区块链类型
            
        Returns:
            dict: 交易详情或None
        """
        # 这里应该调用实际的区块链RPC接口验证交易
        # 为简化示例，我们返回模拟数据
        # 在实际实现中，应该使用web3.py或其他区块链库来验证交易
        
        logger.info(f"验证交易: {tx_hash} on {blockchain}")
        # 模拟验证结果
        return {
            "tx_hash": tx_hash,
            "from_address": "0xSenderAddress",
            "to_address": "0xReceiverAddress",
            "amount": Decimal('1.0'),
            "fee": Decimal('0.001'),
            "block_number": 123456,
            "confirmations": 10,
            "status": "success"
        }
    
    def listen_for_deposits(self, blockchain: str):
        """
        监听存款事件
        
        Args:
            blockchain: 区块链类型
        """
        # 这里应该实现实际的事件监听逻辑
        # 为简化示例，我们只记录日志
        logger.info(f"开始监听 {blockchain} 区块链上的存款事件")
    
    def get_pending_deposits(self) -> List[Transaction]:
        """
        获取待处理的存款交易
        
        Returns:
            List[Transaction]: 待处理的存款交易列表
        """
        return self.db.query(Transaction).filter(
            and_(
                Transaction.transaction_type == TransactionType.DEPOSIT,
                Transaction.status == TransactionStatus.PENDING
            )
        ).all()
    
    def _log_audit(self, user_id: int, action: str, table_name: str, 
                   record_id: int, old_values: dict = None, new_values: dict = None):
        """
        记录审计日志
        
        Args:
            user_id: 用户ID
            action: 操作类型
            table_name: 表名
            record_id: 记录ID
            old_values: 旧值
            new_values: 新值
        """
        from app.models.blockchain import AuditLog
        
        audit_log = AuditLog(
            user_id=user_id,
            action=action,
            table_name=table_name,
            record_id=record_id,
            old_values=json.dumps(old_values) if old_values else None,
            new_values=json.dumps(new_values) if new_values else None
        )
        
        self.db.add(audit_log)