from sqlalchemy.orm import Session
from app.models.wallet import Wallet
from app.models.user import User
from typing import Optional, List

class WalletService:
    """钱包服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_wallet(self, wallet_id: int) -> Optional[Wallet]:
        """根据ID获取钱包"""
        return self.db.query(Wallet).filter(Wallet.id == wallet_id).first()
    
    def get_user_wallets(self, user_id: int) -> List[Wallet]:
        """获取用户的所有钱包"""
        return self.db.query(Wallet).filter(Wallet.user_id == user_id).all()
    
    def get_user_wallet_by_currency(self, user_id: int, currency: str) -> Optional[Wallet]:
        """根据货币类型获取用户钱包"""
        return self.db.query(Wallet).filter(
            Wallet.user_id == user_id,
            Wallet.currency == currency
        ).first()
    
    def create_wallet(self, user_id: int, currency: str, address: str, 
                     label: Optional[str] = None) -> Optional[Wallet]:
        """创建钱包"""
        # 检查用户是否存在
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return None
        
        # 检查是否已存在相同货币的钱包
        existing_wallet = self.get_user_wallet_by_currency(user_id, currency)
        if existing_wallet:
            return None
        
        # 创建钱包对象
        wallet = Wallet(
            user_id=user_id,
            currency=currency,
            address=address,
            label=label
        )
        
        # 添加到数据库
        self.db.add(wallet)
        self.db.commit()
        self.db.refresh(wallet)
        
        return wallet
    
    def update_wallet(self, wallet_id: int, **kwargs) -> Optional[Wallet]:
        """更新钱包"""
        wallet = self.get_wallet(wallet_id)
        if not wallet:
            return None
        
        # 更新钱包信息
        for field, value in kwargs.items():
            if hasattr(wallet, field):
                setattr(wallet, field, value)
        
        self.db.commit()
        self.db.refresh(wallet)
        
        return wallet
    
    def delete_wallet(self, wallet_id: int) -> bool:
        """删除钱包"""
        wallet = self.get_wallet(wallet_id)
        if not wallet:
            return False
        
        self.db.delete(wallet)
        self.db.commit()
        
        return True
    
    def get_wallet_balance(self, wallet_id: int) -> Optional[float]:
        """获取钱包余额"""
        wallet = self.get_wallet(wallet_id)
        return wallet.balance if wallet else None
    
    def update_wallet_balance(self, wallet_id: int, amount: float) -> Optional[float]:
        """更新钱包余额"""
        wallet = self.get_wallet(wallet_id)
        if not wallet:
            return None
        
        wallet.balance = amount
        self.db.commit()
        
        return wallet.balance

# 创建服务实例的工厂函数
def get_wallet_service(db: Session):
    return WalletService(db)