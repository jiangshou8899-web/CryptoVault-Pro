from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from decimal import Decimal

from app.database import get_db
from app.models.user import User
from app.models.portfolio import Portfolio, PortfolioItem, Watchlist, WatchlistItem
from app.models.crypto import Token
from app.schemas.portfolio import (
    PortfolioCreate, PortfolioUpdate, PortfolioResponse,
    PortfolioItemCreate, PortfolioItemUpdate, PortfolioItemResponse,
    WatchlistCreate, WatchlistUpdate, WatchlistResponse,
    WatchlistItemCreate, WatchlistItemUpdate, WatchlistItemResponse
)
from app.core.dependencies import get_current_user, get_current_admin_user

router = APIRouter(prefix="/portfolio", tags=["投资组合"])

@router.get("/", response_model=List[PortfolioResponse])
def list_portfolios(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户投资组合列表"""
    portfolios = db.query(Portfolio).filter(Portfolio.user_id == current_user.id).offset(skip).limit(limit).all()
    return portfolios

@router.post("/", response_model=PortfolioResponse)
def create_portfolio(
    portfolio: PortfolioCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建投资组合"""
    db_portfolio = Portfolio(**portfolio.dict(), user_id=current_user.id)
    db.add(db_portfolio)
    db.commit()
    db.refresh(db_portfolio)
    return db_portfolio

@router.get("/{portfolio_id}", response_model=PortfolioResponse)
def get_portfolio(
    portfolio_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取特定投资组合"""
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="投资组合未找到")
    
    return portfolio

@router.put("/{portfolio_id}", response_model=PortfolioResponse)
def update_portfolio(
    portfolio_id: int,
    portfolio_update: PortfolioUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新投资组合"""
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="投资组合未找到")
    
    for key, value in portfolio_update.dict(exclude_unset=True).items():
        setattr(portfolio, key, value)
    
    db.commit()
    db.refresh(portfolio)
    return portfolio

@router.delete("/{portfolio_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_portfolio(
    portfolio_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除投资组合"""
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="投资组合未找到")
    
    db.delete(portfolio)
    db.commit()
    return

@router.get("/{portfolio_id}/items", response_model=List[PortfolioItemResponse])
def list_portfolio_items(
    portfolio_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取投资组合项目列表"""
    # 验证投资组合属于当前用户
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="投资组合未找到")
    
    items = db.query(PortfolioItem).filter(PortfolioItem.portfolio_id == portfolio_id).all()
    return items

@router.post("/{portfolio_id}/items", response_model=PortfolioItemResponse)
def create_portfolio_item(
    portfolio_id: int,
    item: PortfolioItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建投资组合项目"""
    # 验证投资组合属于当前用户
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="投资组合未找到")
    
    # 验证代币存在
    token = db.query(Token).filter(Token.id == item.token_id).first()
    if not token:
        raise HTTPException(status_code=404, detail="代币未找到")
    
    db_item = PortfolioItem(**item.dict(), portfolio_id=portfolio_id)
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

@router.put("/items/{item_id}", response_model=PortfolioItemResponse)
def update_portfolio_item(
    item_id: int,
    item_update: PortfolioItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新投资组合项目"""
    item = db.query(PortfolioItem).filter(PortfolioItem.id == item_id).first()
    
    if not item:
        raise HTTPException(status_code=404, detail="投资组合项目未找到")
    
    # 验证项目属于当前用户
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == item.portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="投资组合项目未找到")
    
    for key, value in item_update.dict(exclude_unset=True).items():
        setattr(item, key, value)
    
    db.commit()
    db.refresh(item)
    return item

@router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_portfolio_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除投资组合项目"""
    item = db.query(PortfolioItem).filter(PortfolioItem.id == item_id).first()
    
    if not item:
        raise HTTPException(status_code=404, detail="投资组合项目未找到")
    
    # 验证项目属于当前用户
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == item.portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="投资组合项目未找到")
    
    db.delete(item)
    db.commit()
    return

# 自选列表相关端点
@router.get("/watchlists", response_model=List[WatchlistResponse])
def list_watchlists(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户自选列表"""
    watchlists = db.query(Watchlist).filter(Watchlist.user_id == current_user.id).offset(skip).limit(limit).all()
    return watchlists

@router.post("/watchlists", response_model=WatchlistResponse)
def create_watchlist(
    watchlist: WatchlistCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建自选列表"""
    db_watchlist = Watchlist(**watchlist.dict(), user_id=current_user.id)
    db.add(db_watchlist)
    db.commit()
    db.refresh(db_watchlist)
    return db_watchlist

@router.get("/watchlists/{watchlist_id}", response_model=WatchlistResponse)
def get_watchlist(
    watchlist_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取特定自选列表"""
    watchlist = db.query(Watchlist).filter(
        Watchlist.id == watchlist_id,
        Watchlist.user_id == current_user.id
    ).first()
    
    if not watchlist:
        raise HTTPException(status_code=404, detail="自选列表未找到")
    
    return watchlist

@router.put("/watchlists/{watchlist_id}", response_model=WatchlistResponse)
def update_watchlist(
    watchlist_id: int,
    watchlist_update: WatchlistUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新自选列表"""
    watchlist = db.query(Watchlist).filter(
        Watchlist.id == watchlist_id,
        Watchlist.user_id == current_user.id
    ).first()
    
    if not watchlist:
        raise HTTPException(status_code=404, detail="自选列表未找到")
    
    for key, value in watchlist_update.dict(exclude_unset=True).items():
        setattr(watchlist, key, value)
    
    db.commit()
    db.refresh(watchlist)
    return watchlist

@router.delete("/watchlists/{watchlist_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_watchlist(
    watchlist_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除自选列表"""
    watchlist = db.query(Watchlist).filter(
        Watchlist.id == watchlist_id,
        Watchlist.user_id == current_user.id
    ).first()
    
    if not watchlist:
        raise HTTPException(status_code=404, detail="自选列表未找到")
    
    db.delete(watchlist)
    db.commit()
    return

@router.get("/watchlists/{watchlist_id}/items", response_model=List[WatchlistItemResponse])
def list_watchlist_items(
    watchlist_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取自选列表项目"""
    # 验证自选列表属于当前用户
    watchlist = db.query(Watchlist).filter(
        Watchlist.id == watchlist_id,
        Watchlist.user_id == current_user.id
    ).first()
    
    if not watchlist:
        raise HTTPException(status_code=404, detail="自选列表未找到")
    
    items = db.query(WatchlistItem).filter(WatchlistItem.watchlist_id == watchlist_id).all()
    return items

@router.post("/watchlists/{watchlist_id}/items", response_model=WatchlistItemResponse)
def create_watchlist_item(
    watchlist_id: int,
    item: WatchlistItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建自选列表项目"""
    # 验证自选列表属于当前用户
    watchlist = db.query(Watchlist).filter(
        Watchlist.id == watchlist_id,
        Watchlist.user_id == current_user.id
    ).first()
    
    if not watchlist:
        raise HTTPException(status_code=404, detail="自选列表未找到")
    
    # 验证代币存在
    token = db.query(Token).filter(Token.id == item.token_id).first()
    if not token:
        raise HTTPException(status_code=404, detail="代币未找到")
    
    db_item = WatchlistItem(**item.dict(), watchlist_id=watchlist_id)
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

@router.put("/watchlist-items/{item_id}", response_model=WatchlistItemResponse)
def update_watchlist_item(
    item_id: int,
    item_update: WatchlistItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新自选列表项目"""
    item = db.query(WatchlistItem).filter(WatchlistItem.id == item_id).first()
    
    if not item:
        raise HTTPException(status_code=404, detail="自选列表项目未找到")
    
    # 验证项目属于当前用户
    watchlist = db.query(Watchlist).filter(
        Watchlist.id == item.watchlist_id,
        Watchlist.user_id == current_user.id
    ).first()
    
    if not watchlist:
        raise HTTPException(status_code=404, detail="自选列表项目未找到")
    
    for key, value in item_update.dict(exclude_unset=True).items():
        setattr(item, key, value)
    
    db.commit()
    db.refresh(item)
    return item

@router.delete("/watchlist-items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_watchlist_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除自选列表项目"""
    item = db.query(WatchlistItem).filter(WatchlistItem.id == item_id).first()
    
    if not item:
        raise HTTPException(status_code=404, detail="自选列表项目未找到")
    
    # 验证项目属于当前用户
    watchlist = db.query(Watchlist).filter(
        Watchlist.id == item.watchlist_id,
        Watchlist.user_id == current_user.id
    ).first()
    
    if not watchlist:
        raise HTTPException(status_code=404, detail="自选列表项目未找到")
    
    db.delete(item)
    db.commit()
    return