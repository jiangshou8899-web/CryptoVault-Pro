from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..models.blockchain import BlockchainTransaction, BlockchainWallet, TransactionType, TransactionStatus, WalletType
from ..schemas.blockchain import (
    BalanceResponse, 
    WithdrawalRequest, 
    WithdrawalResponse,
    TransactionResponse,
    ReconciliationResponse,
    TransactionCreate, TransactionUpdate, WalletCreate, WalletResponse, WalletBalanceResponse, AuditLogResponse
)
from ..services.blockchain import BlockchainService
from ..core.dependencies import get_db, get_current_user, get_current_admin_user
from ..models.user import User

router = APIRouter(prefix="/api/v1/blockchain", tags=["blockchain"])

@router.get("/balance", response_model=BalanceResponse)
def get_user_balance(
    blockchain: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    用户查询余额
    
    Args:
        blockchain: 区块链类型（可选）
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        BalanceResponse: 余额信息
    """
    balance_service = BalanceService(db)
    balance_info = balance_service.get_user_balance(current_user.id, blockchain)
    return balance_info

@router.post("/withdraw", response_model=WithdrawalResponse)
def request_withdrawal(
    request: WithdrawalRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    用户提现申请
    
    Args:
        request: 提现请求
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        WithdrawalResponse: 提现响应
    """
    # 查找用户的钱包
    wallet = db.query(Wallet).filter(
        Wallet.user_id == current_user.id,
        Wallet.blockchain == request.blockchain,
        Wallet.id == request.wallet_id
    ).first()
    
    if not wallet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="钱包未找到"
        )
    
    withdrawal_service = WithdrawalService(db)
    transaction = withdrawal_service.initiate_withdrawal(
        user_id=current_user.id,
        wallet_id=request.wallet_id,
        to_address=request.to_address,
        amount=Decimal(str(request.amount)),
        blockchain=request.blockchain
    )
    
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="提现申请失败"
        )
    
    return WithdrawalResponse(
        transaction_id=transaction.id,
        status=transaction.status.value,
        amount=str(transaction.amount),
        to_address=transaction.to_address
    )

@router.get("/admin/transactions", response_model=List[TransactionResponse])
def get_all_transactions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    admin_user: User = Depends(get_current_admin_user)
):
    """
    管理员查看所有交易
    
    Args:
        skip: 跳过记录数
        limit: 限制记录数
        db: 数据库会话
        admin_user: 管理员用户
        
    Returns:
        List[TransactionResponse]: 交易列表
    """
    transactions = db.query(Transaction).offset(skip).limit(limit).all()
    return transactions

@router.get("/admin/reconciliation", response_model=ReconciliationResponse)
def perform_reconciliation(
    blockchain: str = None,
    db: Session = Depends(get_db),
    admin_user: User = Depends(get_current_admin_user)
):
    """
    管理员执行对账
    
    Args:
        blockchain: 区块链类型（可选）
        db: 数据库会话
        admin_user: 管理员用户
        
    Returns:
        ReconciliationResponse: 对账结果
    """
    balance_service = BalanceService(db)
    result = balance_service.perform_reconciliation(blockchain)
    
    if 'error' in result:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=result['error']
        )
    
    return result

@router.get("/admin/transaction/{tx_hash}", response_model=TransactionResponse)
def get_transaction_by_hash(
    tx_hash: str,
    db: Session = Depends(get_db),
    admin_user: User = Depends(get_current_admin_user)
):
    """
    管理员根据交易哈希查看交易详情
    
    Args:
        tx_hash: 交易哈希
        db: 数据库会话
        admin_user: 管理员用户
        
    Returns:
        TransactionResponse: 交易详情
    """
    transaction = db.query(Transaction).filter(Transaction.tx_hash == tx_hash).first()
    
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="交易未找到"
        )
    
    return transaction