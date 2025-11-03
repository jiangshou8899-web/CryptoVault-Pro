from sqlalchemy import Column, Integer, String, DECIMAL, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .base import BaseModel

class TransactionStatus(str, enum.Enum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"

class TransactionType(str, enum.Enum):
    DEPOSIT = "DEPOSIT"
    WITHDRAWAL = "WITHDRAWAL"
    TRANSFER = "TRANSFER"
    TRADE = "TRADE"

class Transaction(BaseModel):
    __tablename__ = "transactions"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    transaction_type = Column(Enum(TransactionType), nullable=False)
    status = Column(Enum(TransactionStatus), default=TransactionStatus.PENDING)
    
    # 金额信息
    amount = Column(DECIMAL(20, 8), nullable=False)
    fee = Column(DECIMAL(20, 8), default=0)
    currency = Column(String(10), default="USD")
    
    # 交易详情
    from_address = Column(String(255), nullable=True)
    to_address = Column(String(255), nullable=True)
    transaction_hash = Column(String(255), unique=True, nullable=True)
    
    # 时间戳
    processed_at = Column(DateTime, nullable=True)
    confirmed_at = Column(DateTime, nullable=True)
    
    # 备注
    description = Column(String(500), nullable=True)
    extra_data = Column(String(1000), nullable=True)  # JSON格式存储额外信息，重命名metadata以避免与SQLAlchemy关键字冲突
    
    # 关系
    user = relationship("User", back_populates="transactions")