from sqlalchemy.orm import Session
from sqlalchemy import and_
from decimal import Decimal
from typing import Optional
from app.models.blockchain import Transaction, Wallet, TransactionStatus, TransactionType
from app.utils.logger import logger
import json
from datetime import datetime

class WithdrawalService:
    """提现服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def initiate_withdrawal(self, user_id: int, wallet_id: int, to_address: str, 
                           amount: Decimal, blockchain: str) -> Optional[Transaction]:
        """
        发起提现申请
        
        Args:
            user_id: 用户ID
            wallet_id: 钱包ID
            to_address: 接收地址
            amount: 提现金额
            blockchain: 区块链类型
            
        Returns:
            Transaction: 交易记录或None
        """
        try:
            # 获取钱包
            wallet = self.db.query(Wallet).filter(
                Wallet.id == wallet_id,
                Wallet.user_id == user_id
            ).first()
            
            if not wallet:
                logger.error(f"钱包未找到: user_id={user_id}, wallet_id={wallet_id}")
                return None
            
            # 检查余额是否足够（包括冻结余额）
            available_balance = (wallet.balance or Decimal('0')) - (wallet.frozen_balance or Decimal('0'))
            if available_balance < amount:
                logger.error(f"余额不足: 可用={available_balance}, 需要={amount}")
                return None
            
            # 冻结资金
            wallet.frozen_balance = (wallet.frozen_balance or Decimal('0')) + amount
            
            # 创建交易记录（冻结状态）
            transaction = Transaction(
                user_id=user_id,
                wallet_id=wallet_id,
                to_address=to_address,
                amount=amount,
                transaction_type=TransactionType.WITHDRAWAL,
                status=TransactionStatus.FROZEN,
                blockchain=blockchain
            )
            
            self.db.add(transaction)
            self.db.flush()  # 获取transaction.id
            
            # 记录审计日志
            self._log_audit(user_id, "withdrawal_initiated", "transactions", transaction.id,
                          None, {
                              "wallet_id": wallet_id,
                              "to_address": to_address,
                              "amount": str(amount),
                              "frozen_balance_before": str(wallet.frozen_balance - amount),
                              "frozen_balance_after": str(wallet.frozen_balance)
                          })
            
            self.db.commit()
            logger.info(f"提现申请已创建并冻结: transaction_id={transaction.id}")
            return transaction
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"发起提现失败: {str(e)}")
            return None
    
    def process_withdrawal(self, transaction_id: int) -> bool:
        """
        处理提现交易（发送到区块链）
        
        Args:
            transaction_id: 交易ID
            
        Returns:
            bool: 处理是否成功
        """
        try:
            # 获取交易记录
            transaction = self.db.query(Transaction).filter(
                Transaction.id == transaction_id,
                Transaction.transaction_type == TransactionType.WITHDRAWAL,
                Transaction.status == TransactionStatus.FROZEN
            ).first()
            
            if not transaction:
                logger.error(f"未找到待处理的提现交易: transaction_id={transaction_id}")
                return False
            
            # 调用区块链服务发送交易
            tx_result = self._send_transaction_to_blockchain(transaction)
            
            if tx_result and tx_result.get("success"):
                # 更新交易信息
                transaction.tx_hash = tx_result["tx_hash"]
                transaction.status = TransactionStatus.PENDING
                transaction.processed_at = datetime.utcnow()
                transaction.block_number = tx_result.get("block_number")
                
                # 记录审计日志
                self._log_audit(transaction.user_id, "withdrawal_sent", "transactions", transaction.id,
                              {"status": "frozen"},
                              {
                                  "status": "pending",
                                  "tx_hash": tx_result["tx_hash"],
                                  "processed_at": transaction.processed_at.isoformat()
                              })
                
                self.db.commit()
                logger.info(f"提现交易已发送到区块链: transaction_id={transaction_id}, tx_hash={transaction.tx_hash}")
                return True
            else:
                # 提现失败，解冻资金
                self._release_frozen_funds(transaction)
                transaction.status = TransactionStatus.FAILED
                transaction.failed_reason = tx_result.get("error", "Unknown error") if tx_result else "Failed to send transaction"
                
                self.db.commit()
                logger.error(f"提现交易发送失败: transaction_id={transaction_id}, error={transaction.failed_reason}")
                return False
                
        except Exception as e:
            self.db.rollback()
            logger.error(f"处理提现交易失败: {str(e)}")
            return False
    
    def confirm_withdrawal(self, tx_hash: str) -> bool:
        """
        确认提现交易（区块链确认）
        
        Args:
            tx_hash: 交易哈希
            
        Returns:
            bool: 确认是否成功
        """
        try:
            # 获取交易记录
            transaction = self.db.query(Transaction).filter(
                Transaction.tx_hash == tx_hash,
                Transaction.transaction_type == TransactionType.WITHDRAWAL,
                Transaction.status == TransactionStatus.PENDING
            ).first()
            
            if not transaction:
                logger.warning(f"未找到待确认的提现交易: tx_hash={tx_hash}")
                return False
            
            # 验证区块链交易
            is_valid = self._verify_blockchain_transaction(tx_hash, transaction.blockchain)
            
            if is_valid:
                # 更新交易状态
                old_status = transaction.status
                transaction.status = TransactionStatus.CONFIRMED
                transaction.confirmed_at = datetime.utcnow()
                transaction.confirmations = 10  # 模拟确认数
                
                # 扣除冻结资金和余额
                wallet = transaction.wallet
                wallet.frozen_balance = (wallet.frozen_balance or Decimal('0')) - transaction.amount
                wallet.balance = (wallet.balance or Decimal('0')) - transaction.amount
                
                # 记录审计日志
                self._log_audit(transaction.user_id, "withdrawal_confirmed", "transactions", transaction.id,
                              {"status": old_status.value},
                              {
                                  "status": "confirmed",
                                  "confirmed_at": transaction.confirmed_at.isoformat(),
                                  "balance_after": str(wallet.balance),
                                  "frozen_balance_after": str(wallet.frozen_balance)
                              })
                
                self.db.commit()
                logger.info(f"提现交易已确认: tx_hash={tx_hash}")
                return True
            else:
                # 交易验证失败，解冻资金
                self._release_frozen_funds(transaction)
                transaction.status = TransactionStatus.FAILED
                transaction.failed_reason = "Blockchain transaction verification failed"
                
                self.db.commit()
                logger.error(f"提现交易验证失败: tx_hash={tx_hash}")
                return False
                
        except Exception as e:
            self.db.rollback()
            logger.error(f"确认提现交易失败: {str(e)}")
            return False
    
    def _send_transaction_to_blockchain(self, transaction: Transaction) -> Optional[dict]:
        """
        发送交易到区块链
        
        Args:
            transaction: 交易记录
            
        Returns:
            dict: 交易结果
        """
        # 这里应该调用实际的区块链RPC接口发送交易
        # 为简化示例，我们返回模拟数据
        # 在实际实现中，应该使用web3.py或其他区块链库来发送交易
        
        logger.info(f"发送交易到区块链: {transaction.id}")
        # 模拟发送结果
        return {
            "success": True,
            "tx_hash": f"0x{transaction.id}abc123def456",  # 模拟交易哈希
            "block_number": 123456
        }
    
    def _verify_blockchain_transaction(self, tx_hash: str, blockchain: str) -> bool:
        """
        验证区块链交易
        
        Args:
            tx_hash: 交易哈希
            blockchain: 区块链类型
            
        Returns:
            bool: 验证是否成功
        """
        # 这里应该调用实际的区块链RPC接口验证交易
        # 为简化示例，我们直接返回True
        # 在实际实现中，应该使用web3.py或其他区块链库来验证交易
        
        logger.info(f"验证区块链交易: {tx_hash}")
        # 模拟验证结果
        return True
    
    def _release_frozen_funds(self, transaction: Transaction):
        """
        解冻资金
        
        Args:
            transaction: 交易记录
        """
        wallet = transaction.wallet
        if wallet and wallet.frozen_balance and wallet.frozen_balance >= transaction.amount:
            wallet.frozen_balance = wallet.frozen_balance - transaction.amount
            logger.info(f"解冻资金: wallet_id={wallet.id}, amount={transaction.amount}")
    
    def get_pending_withdrawals(self) -> list:
        """
        获取待处理的提现交易
        
        Returns:
            list: 待处理的提现交易列表
        """
        return self.db.query(Transaction).filter(
            and_(
                Transaction.transaction_type == TransactionType.WITHDRAWAL,
                Transaction.status == TransactionStatus.FROZEN
            )
        ).all()
    
    def get_unconfirmed_withdrawals(self) -> list:
        """
        获取未确认的提现交易
        
        Returns:
            list: 未确认的提现交易列表
        """
        return self.db.query(Transaction).filter(
            and_(
                Transaction.transaction_type == TransactionType.WITHDRAWAL,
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