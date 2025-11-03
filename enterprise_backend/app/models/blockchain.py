from sqlalchemy import Column, Integer, String, DECIMAL, DateTime, Boolean, ForeignKey, Index, Text, Enum
from sqlalchemy.orm import relationship
from typing import Optional
from .base import BaseModel
from datetime import datetime
import enum

class TransactionType(str, enum.Enum):
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER = "transfer"
    FEE = "fee"

class TransactionStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    FROZEN = "frozen"

class WalletType(str, enum.Enum):
    HOT = "hot"
    COLD = "cold"
    USER = "user"

# 为兼容性添加别名
Transaction = 'BlockchainTransaction'
Wallet = 'BlockchainWallet'

class BlockchainWallet(BaseModel):
    """区块链钱包表"""
    __tablename__ = "blockchain_wallets"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    address = Column(String(255), unique=True, index=True, nullable=False)
    private_key_encrypted = Column(Text)  # 加密存储私钥
    wallet_type = Column(Enum(WalletType), default=WalletType.USER)
    blockchain = Column(String(50))  # 如: ethereum, bitcoin, polygon等
    balance = Column(DECIMAL(38, 18), default=0)  # 18位小数精度
    frozen_balance = Column(DECIMAL(38, 18), default=0)  # 冻结余额
    is_active = Column(Boolean, default=True)
    
    # 关系
    user = relationship("User", back_populates="blockchain_wallets")
    transactions = relationship("BlockchainTransaction", back_populates="wallet")

class BlockchainTransaction(BaseModel):
    """区块链交易表"""
    __tablename__ = "blockchain_transactions"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    wallet_id = Column(Integer, ForeignKey("blockchain_wallets.id"), nullable=False)
    tx_hash = Column(String(255), unique=True, index=True)  # 区块链交易哈希
    from_address = Column(String(255), index=True)
    to_address = Column(String(255), index=True)
    amount = Column(DECIMAL(38, 18), nullable=False)  # 18位小数精度
    fee = Column(DECIMAL(38, 18), default=0)  # 交易费用
    transaction_type = Column(Enum(TransactionType), nullable=False)
    status = Column(Enum(TransactionStatus), default=TransactionStatus.PENDING)
    blockchain = Column(String(50))  # 如: ethereum, bitcoin, polygon等
    confirmations = Column(Integer, default=0)  # 区块确认数
    block_number = Column(Integer)  # 区块号
    processed_at = Column(DateTime)  # 处理时间
    confirmed_at = Column(DateTime)  # 确认时间
    failed_reason = Column(Text)  # 失败原因
    metadata_json = Column(Text)  # 元数据，JSON格式存储
    
    # 关系
    user = relationship("User", back_populates="blockchain_transactions")
    wallet = relationship("BlockchainWallet", back_populates="transactions")

class AuditLog(BaseModel):
    """审计日志表"""
    __tablename__ = "blockchain_audit_logs"
    
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String(100), nullable=False)  # 操作类型
    table_name = Column(String(50))  # 涉及的表名
    record_id = Column(Integer)  # 涉及的记录ID
    old_values = Column(Text)  # 修改前的值
    new_values = Column(Text)  # 修改后的值
    ip_address = Column(String(45))  # IP地址
    user_agent = Column(Text)  # 用户代理

# 创建索引
Index('ix_blockchain_transactions_status_type', BlockchainTransaction.status, BlockchainTransaction.transaction_type)
Index('ix_blockchain_transactions_created_at', BlockchainTransaction.created_at)
Index('ix_blockchain_transactions_blockchain', BlockchainTransaction.blockchain)
Index('ix_blockchain_wallets_user_blockchain', BlockchainWallet.user_id, BlockchainWallet.blockchain)
Index('ix_blockchain_audit_logs_user_action', AuditLog.user_id, AuditLog.action)