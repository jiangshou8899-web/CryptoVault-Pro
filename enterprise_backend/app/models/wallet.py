from sqlalchemy import Column, Integer, String, DECIMAL, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import BaseModel

class Wallet(BaseModel):
    __tablename__ = "wallets"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    currency = Column(String(10), nullable=False)
    address = Column(String(255), unique=True, nullable=False)
    
    # 余额
    balance = Column(DECIMAL(20, 8), default=0)
    frozen_balance = Column(DECIMAL(20, 8), default=0)
    
    # 安全
    is_active = Column(Boolean, default=True)
    is_primary = Column(Boolean, default=False)
    
    # 备注
    label = Column(String(100), nullable=True)
    description = Column(String(500), nullable=True)
    
    # 关系
    user = relationship("User", back_populates="wallets")