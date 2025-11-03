
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class ChainType(str, Enum):
    ETHEREUM = "ethereum"
    BSC = "bsc"
    POLYGON = "polygon"
    ARBITRUM = "arbitrum"
    AVALANCHE = "avalanche"
    SOLANA = "solana"

class WalletStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    LOCKED = "locked"

class AddressInfo(BaseModel):
    chain: ChainType
    address: str
    derivation_path: Optional[str] = None

class WalletBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    chains: List[ChainType] = Field(default=[ChainType.ETHEREUM])

class WalletCreate(WalletBase):
    password: str = Field(..., min_length=8)

class WalletImport(WalletBase):
    private_key: str
    password: str = Field(..., min_length=8)

class Wallet(WalletBase):
    id: str
    status: WalletStatus
    addresses: List[AddressInfo]
    created_at: datetime
    updated_at: datetime

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class TransactionType(str, Enum):
    SEND = "send"
    RECEIVE = "receive"
    SWAP = "swap"
    CONTRACT_INTERACTION = "contract_interaction"

class TransactionStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    FAILED = "failed"

class Transaction(BaseModel):
    id: str
    wallet_id: str
    chain: ChainType
    hash: str
    type: TransactionType
    status: TransactionStatus
    from_address: str
    to_address: str
    amount: str
    token_symbol: Optional[str] = None
    gas_used: Optional[str] = None
    gas_price: Optional[str] = None
    block_number: Optional[int] = None
    timestamp: datetime

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class Balance(BaseModel):
    chain: ChainType
    address: str
    native_balance: str
    tokens: Dict[str, str]  # token_address -> balance
    last_updated: datetime

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class WalletSecurity(BaseModel):
    wallet_id: str
    encryption_method: str
    salt: str
    iv: str
    is_encrypted: bool = True
    backup_status: Optional[str] = None
    last_backup: Optional[datetime] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
