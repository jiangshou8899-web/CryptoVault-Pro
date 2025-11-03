from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from decimal import Decimal

from app.database import get_db
from app.models.user import User
from app.models.crypto import Token, Order, Wallet, OrderType, OrderStatus, PriceHistory, WalletAddress
from app.schemas.crypto import (
    TokenCreate, TokenUpdate, TokenResponse,
    OrderCreate, OrderResponse,
    PriceHistoryResponse,
    WalletAddressCreate, WalletAddressResponse
)
from app.services.crypto import CryptoService
from app.core.dependencies import get_current_user, get_current_admin_user

router = APIRouter(prefix="/crypto", tags=["加密货币"])

@router.get("/tokens", response_model=List[TokenResponse])
def list_tokens(
    skip: int = 0,
    limit: int = 100,
    blockchain: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取代币列表"""
    query = db.query(Token).filter(Token.is_active == True)
    
    if blockchain:
        query = query.filter(Token.blockchain == blockchain)
    
    tokens = query.offset(skip).limit(limit).all()
    return tokens

@router.get("/tokens/{token_id}", response_model=TokenResponse)
def get_token(
    token_id: int,
    db: Session = Depends(get_db)
):
    """获取特定代币信息"""
    token = db.query(Token).filter(Token.id == token_id).first()
    if not token:
        raise HTTPException(status_code=404, detail="代币未找到")
    return token

@router.post("/tokens", response_model=TokenResponse)
def create_token(
    token: TokenCreate,
    db: Session = Depends(get_db),
    admin_user: User = Depends(get_current_admin_user)
):
    """创建新代币（仅管理员）"""
    db_token = Token(**token.dict())
    db.add(db_token)
    db.commit()
    db.refresh(db_token)
    return db_token

@router.put("/tokens/{token_id}", response_model=TokenResponse)
def update_token(
    token_id: int,
    token_update: TokenUpdate,
    db: Session = Depends(get_db),
    admin_user: User = Depends(get_current_admin_user)
):
    """更新代币信息（仅管理员）"""
    db_token = db.query(Token).filter(Token.id == token_id).first()
    if not db_token:
        raise HTTPException(status_code=404, detail="代币未找到")
    
    for key, value in token_update.dict(exclude_unset=True).items():
        setattr(db_token, key, value)
    
    db.commit()
    db.refresh(db_token)
    return db_token

@router.post("/trade", response_model=OrderResponse)
def create_order(
    order: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建交易订单"""
    crypto_service = CryptoService(db)
    result = crypto_service.create_order(
        user_id=current_user.id,
        token_id=order.token_id,
        wallet_id=order.wallet_id,
        order_type=order.order_type,
        amount=Decimal(str(order.amount)),
        price=Decimal(str(order.price))
    )
    
    if not result:
        raise HTTPException(status_code=400, detail="创建订单失败")
    
    return result

@router.get("/orders", response_model=List[OrderResponse])
def list_orders(
    skip: int = 0,
    limit: int = 100,
    status: Optional[OrderStatus] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户订单列表"""
    query = db.query(Order).filter(Order.user_id == current_user.id)
    
    if status:
        query = query.filter(Order.status == status)
    
    orders = query.offset(skip).limit(limit).all()
    return orders

@router.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取特定订单信息"""
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="订单未找到")
    
    return order

@router.get("/price-history/{token_id}", response_model=List[PriceHistoryResponse])
def get_price_history(
    token_id: int,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """获取代币价格历史"""
    # 这里应该实现实际的价格历史查询逻辑
    # 为简化示例，我们返回空列表
    return []

@router.post("/wallet-addresses", response_model=WalletAddressResponse)
def add_wallet_address(
    wallet_address: WalletAddressCreate,
    db: Session = Depends(get_db),
    admin_user: User = Depends(get_current_admin_user)
):
    """添加钱包地址（仅管理员）"""
    # 检查地址是否已存在
    existing = db.query(WalletAddress).filter(
        WalletAddress.address == wallet_address.address,
        WalletAddress.blockchain == wallet_address.blockchain
    ).first()
    
    if existing:
        return existing
    
    db_wallet_address = WalletAddress(**wallet_address.dict())
    db.add(db_wallet_address)
    db.commit()
    db.refresh(db_wallet_address)
    return db_wallet_address

@router.get("/wallet-addresses/{address}", response_model=WalletAddressResponse)
def get_wallet_address(
    address: str,
    blockchain: str,
    db: Session = Depends(get_db)
):
    """获取钱包地址信息"""
    wallet_address = db.query(WalletAddress).filter(
        WalletAddress.address == address,
        WalletAddress.blockchain == blockchain
    ).first()
    
    if not wallet_address:
        raise HTTPException(status_code=404, detail="钱包地址未找到")
    
    return wallet_address