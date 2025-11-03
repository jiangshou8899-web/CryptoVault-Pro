from fastapi import APIRouter
from .auth import router as auth_router
from .users import router as users_router
from .admin import router as admin_router
from .wallets import router as wallets_router
from .transactions import router as transactions_router
from .analytics import router as analytics_router
from .blockchain import router as blockchain_router
from .crypto import router as crypto_router
from .portfolio import router as portfolio_router
from .market import router as market_router

# 创建API路由聚合器
router = APIRouter(prefix="/api/v1")

# 包含所有子路由
router.include_router(auth_router)
router.include_router(users_router)
router.include_router(admin_router)
router.include_router(wallets_router)
router.include_router(transactions_router)
router.include_router(analytics_router)
router.include_router(blockchain_router)
router.include_router(crypto_router)
router.include_router(portfolio_router)
router.include_router(market_router)

@router.get("/")
def api_root():
    return {"message": "CryptoVault Pro API", "version": "1.0.0"}