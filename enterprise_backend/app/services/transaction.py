from sqlalchemy.orm import Session
from app.models.transaction import Transaction
from app.models.user import User
from app.models.wallet import Wallet
from typing import Optional, List

class TransactionService:
    """交易服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_transaction(self, transaction_id: int) -> Optional[Transaction]:
        """根据ID获取交易"""
        return self.db.query(Transaction).filter(Transaction.id == transaction_id).first()
    
    def get_user_transactions(self, user_id: int, skip: int = 0, limit: int = 100) -> List[Transaction]:
        """获取用户交易记录"""
        return self.db.query(Transaction).filter(Transaction.user_id == user_id).offset(skip).limit(limit).all()
    
    def create_transaction(self, user_id: int, transaction_type: str, amount: float,
                         currency: str = "USD", from_address: Optional[str] = None,
                         to_address: Optional[str] = None, description: Optional[str] = None) -> Optional[Transaction]:
        """创建交易"""
        # 检查用户是否存在
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return None
        
        # 创建交易对象
        transaction = Transaction(
            user_id=user_id,
            transaction_type=transaction_type,
            amount=amount,
            currency=currency,
            from_address=from_address,
            to_address=to_address,
            description=description
        )
        
        # 添加到数据库
        self.db.add(transaction)
        self.db.commit()
        self.db.refresh(transaction)
        
        return transaction
    
    def update_transaction_status(self, transaction_id: int, status: str) -> Optional[Transaction]:
        """更新交易状态"""
        transaction = self.get_transaction(transaction_id)
        if not transaction:
            return None
        
        transaction.status = status
        self.db.commit()
        self.db.refresh(transaction)
        
        return transaction
    
    def cancel_transaction(self, transaction_id: int) -> bool:
        """取消交易"""
        transaction = self.get_transaction(transaction_id)
        if not transaction or transaction.status != "PENDING":
            return False
        
        transaction.status = "CANCELLED"
        self.db.commit()
        
        return True
    
    def get_transaction_stats(self, user_id: Optional[int] = None) -> dict:
        """获取交易统计"""
        query = self.db.query(Transaction)
        
        if user_id:
            query = query.filter(Transaction.user_id == user_id)
        
        total_transactions = query.count()
        completed_transactions = query.filter(Transaction.status == "COMPLETED").count()
        pending_transactions = query.filter(Transaction.status == "PENDING").count()
        failed_transactions = query.filter(Transaction.status == "FAILED").count()
        
        return {
            "total": total_transactions,
            "completed": completed_transactions,
            "pending": pending_transactions,
            "failed": failed_transactions
        }

# 创建服务实例的工厂函数
def get_transaction_service(db: Session):
    return TransactionService(db)