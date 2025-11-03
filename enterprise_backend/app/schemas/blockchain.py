from pydantic import BaseModel
from typing import List, Optional
from decimal import Decimal
from datetime import datetime

class BalanceResponse(BaseModel):
    """余额响应模型"""
    user_id: int
    total_balance: str
    total_frozen: str
    available_balance: str
    wallets: List[dict]

class WithdrawalRequest(BaseModel):
    """提现请求模型"""
    wallet_id: int
    to_address: str
    amount: float
    blockchain: str

class WithdrawalResponse(BaseModel):
    """提现响应模型"""
    transaction_id: int
    status: str
    amount: str
    to_address: str

class WalletCreate(BaseModel):
    """创建钱包请求模型"""
    blockchain: str
    wallet_type: str

class WalletResponse(BaseModel):
    """钱包响应模型"""
    id: int
    user_id: int
    address: str
    wallet_type: str
    blockchain: str
    balance: str
    frozen_balance: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

class WalletBalanceResponse(BaseModel):
    """钱包余额响应模型"""
    wallet_id: int
    balance: str

class TransactionCreate(BaseModel):
    """创建交易请求模型"""
    wallet_id: int
    to_address: str
    amount: float
    blockchain: str
    transaction_type: str

class TransactionUpdate(BaseModel):
    """更新交易请求模型"""
    status: Optional[str] = None
    confirmations: Optional[int] = None
    block_number: Optional[int] = None
    processed_at: Optional[datetime] = None
    confirmed_at: Optional[datetime] = None
    failed_reason: Optional[str] = None

class TransactionResponse(BaseModel):
    """交易响应模型"""
    id: int
    user_id: int
    wallet_id: int
    tx_hash: Optional[str]
    from_address: Optional[str]
    to_address: Optional[str]
    amount: str
    fee: str
    transaction_type: str
    status: str
    blockchain: Optional[str]
    confirmations: int
    block_number: Optional[int]
    processed_at: Optional[datetime]
    confirmed_at: Optional[datetime]
    failed_reason: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class AuditLogResponse(BaseModel):
    """审计日志响应模型"""
    id: int
    user_id: Optional[int]
    action: str
    table_name: Optional[str]
    record_id: Optional[int]
    old_values: Optional[str]
    new_values: Optional[str]
    ip_address: Optional[str]
    user_agent: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class ReconciliationResponse(BaseModel):
    """对账响应模型"""
    system_balance: str
    system_frozen: str
    total_deposits: str
    total_withdrawals: str
    theoretical_balance: str
    discrepancy: str
    is_balanced: bool
    blockchain: Optional[str]