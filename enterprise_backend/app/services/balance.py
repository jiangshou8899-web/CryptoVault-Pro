from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from decimal import Decimal
from typing import Dict, List, Tuple
from app.models.blockchain import Wallet, Transaction, TransactionType, TransactionStatus
from app.utils.logger import logger

class BalanceService:
    """余额服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_user_balance(self, user_id: int, blockchain: str = None) -> Dict:
        """
        获取用户余额
        
        Args:
            user_id: 用户ID
            blockchain: 区块链类型（可选）
            
        Returns:
            Dict: 余额信息
        """
        query = self.db.query(Wallet).filter(Wallet.user_id == user_id)
        
        if blockchain:
            query = query.filter(Wallet.blockchain == blockchain)
        
        wallets = query.all()
        
        total_balance = Decimal('0')
        total_frozen = Decimal('0')
        balances = []
        
        for wallet in wallets:
            balance = wallet.balance or Decimal('0')
            frozen = wallet.frozen_balance or Decimal('0')
            
            balances.append({
                'wallet_id': wallet.id,
                'address': wallet.address,
                'blockchain': wallet.blockchain,
                'balance': balance,
                'frozen_balance': frozen,
                'available_balance': balance - frozen
            })
            
            total_balance += balance
            total_frozen += frozen
        
        return {
            'user_id': user_id,
            'total_balance': total_balance,
            'total_frozen': total_frozen,
            'available_balance': total_balance - total_frozen,
            'wallets': balances
        }
    
    def get_wallet_balance(self, wallet_id: int) -> Dict:
        """
        获取特定钱包余额
        
        Args:
            wallet_id: 钱包ID
            
        Returns:
            Dict: 钱包余额信息
        """
        wallet = self.db.query(Wallet).filter(Wallet.id == wallet_id).first()
        
        if not wallet:
            return None
        
        balance = wallet.balance or Decimal('0')
        frozen = wallet.frozen_balance or Decimal('0')
        
        return {
            'wallet_id': wallet.id,
            'user_id': wallet.user_id,
            'address': wallet.address,
            'blockchain': wallet.blockchain,
            'balance': balance,
            'frozen_balance': frozen,
            'available_balance': balance - frozen
        }
    
    def perform_reconciliation(self, blockchain: str = None) -> Dict:
        """
        执行对账
        
        Args:
            blockchain: 区块链类型（可选）
            
        Returns:
            Dict: 对账结果
        """
        try:
            # 计算系统总余额
            wallet_query = self.db.query(
                func.sum(Wallet.balance).label('total_balance'),
                func.sum(Wallet.frozen_balance).label('total_frozen')
            )
            
            if blockchain:
                wallet_query = wallet_query.filter(Wallet.blockchain == blockchain)
                
            wallet_summary = wallet_query.first()
            
            system_balance = wallet_summary.total_balance or Decimal('0')
            system_frozen = wallet_summary.total_frozen or Decimal('0')
            
            # 计算交易总流入和流出
            deposit_query = self.db.query(
                func.sum(Transaction.amount).label('total_deposits')
            ).filter(
                Transaction.transaction_type == TransactionType.DEPOSIT,
                Transaction.status == TransactionStatus.CONFIRMED
            )
            
            withdrawal_query = self.db.query(
                func.sum(Transaction.amount).label('total_withdrawals')
            ).filter(
                Transaction.transaction_type == TransactionType.WITHDRAWAL,
                Transaction.status == TransactionStatus.CONFIRMED
            )
            
            if blockchain:
                deposit_query = deposit_query.filter(Transaction.blockchain == blockchain)
                withdrawal_query = withdrawal_query.filter(Transaction.blockchain == blockchain)
            
            total_deposits = deposit_query.first().total_deposits or Decimal('0')
            total_withdrawals = withdrawal_query.first().total_withdrawals or Decimal('0')
            
            # 计算理论余额（存款 - 提现）
            theoretical_balance = total_deposits - total_withdrawals
            
            # 对账结果
            discrepancy = system_balance - theoretical_balance
            
            return {
                'system_balance': system_balance,
                'system_frozen': system_frozen,
                'total_deposits': total_deposits,
                'total_withdrawals': total_withdrawals,
                'theoretical_balance': theoretical_balance,
                'discrepancy': discrepancy,
                'is_balanced': discrepancy == Decimal('0'),
                'blockchain': blockchain
            }
            
        except Exception as e:
            logger.error(f"对账过程出错: {str(e)}")
            return {
                'error': str(e),
                'is_balanced': False
            }
    
    def get_balance_history(self, user_id: int, days: int = 30) -> List[Dict]:
        """
        获取用户余额历史
        
        Args:
            user_id: 用户ID
            days: 天数
            
        Returns:
            List[Dict]: 余额历史记录
        """
        # 这里应该查询历史余额记录表
        # 为简化示例，我们返回空列表
        # 在实际实现中，应该有一个余额历史表来记录每日余额
        
        logger.info(f"获取用户余额历史: user_id={user_id}, days={days}")
        return []
    
    def freeze_balance(self, wallet_id: int, amount: Decimal) -> bool:
        """
        冻结余额
        
        Args:
            wallet_id: 钱包ID
            amount: 冻结金额
            
        Returns:
            bool: 操作是否成功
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
            logger.info(f"冻结余额成功: wallet_id={wallet_id}, amount={amount}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"冻结余额失败: {str(e)}")
            return False
    
    def unfreeze_balance(self, wallet_id: int, amount: Decimal) -> bool:
        """
        解冻余额
        
        Args:
            wallet_id: 钱包ID
            amount: 解冻金额
            
        Returns:
            bool: 操作是否成功
        """
        try:
            wallet = self.db.query(Wallet).filter(Wallet.id == wallet_id).first()
            
            if not wallet:
                logger.error(f"钱包未找到: wallet_id={wallet_id}")
                return False
            
            # 检查冻结余额
            if (wallet.frozen_balance or Decimal('0')) < amount:
                logger.error(f"冻结余额不足: 冻结={wallet.frozen_balance}, 需要={amount}")
                return False
            
            # 解冻资金
            wallet.frozen_balance = (wallet.frozen_balance or Decimal('0')) - amount
            
            self.db.commit()
            logger.info(f"解冻余额成功: wallet_id={wallet_id}, amount={amount}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"解冻余额失败: {str(e)}")
            return False