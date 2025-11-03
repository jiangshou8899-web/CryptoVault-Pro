from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from .base import TimestampSchema

class TransactionCreate(BaseModel):
    """创建交易请求"""
    user_id: int
    transaction_type: str
    amount: float
    currency: str = "USD"
    from_address: Optional[str] = None
    to_address: Optional[str] = None
    description: Optional[str] = None

class TransactionUpdate(BaseModel):
    """更新交易请求"""
    status: Optional[str] = None
    processed_at: Optional[datetime] = None
    confirmed_at: Optional[datetime] = None

class TransactionResponse(TimestampSchema):
    """交易响应"""
    id: int
    user_id: int
    transaction_type: str
    status: str
    amount: float
    fee: float
    currency: str
    from_address: Optional[str] = None
    to_address: Optional[str] = None
    transaction_hash: Optional[str] = None
    processed_at: Optional[datetime] = None
    confirmed_at: Optional[datetime] = None
    description: Optional[str] = None