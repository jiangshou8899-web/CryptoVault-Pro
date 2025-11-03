#!/usr/bin/env python3
"""
CryptoVault Pro 自定义启动脚本
只注册用户选择的模块
"""

import uvicorn
from fastapi import FastAPI
from config import get_settings
from utils.logger import logger

# 获取配置
settings = get_settings()

# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG
)

# 根据选择的模块注册路由
from modules.cold_wallet import router as cold_wallet_router
from modules.dex_aggregator import router as dex_router
from modules.ai_recommendation import router as ai_router
from modules.token_sniper import router as sniper_router
from modules.data_transparency import router as data_router
from modules.market_sentiment import router as sentiment_router
from modules.solana_dex import router as solana_dex_router
from modules.bridge import router as bridge_router
from modules.flashbots import router as flashbots_router

app.include_router(cold_wallet_router, prefix="/api/wallet", tags=["多链冷钱包"])
app.include_router(dex_router, prefix="/api/dex", tags=["DEX交易聚合"])
app.include_router(ai_router, prefix="/api/ai", tags=["AI智能推荐"])
app.include_router(sniper_router, prefix="/api/sniper", tags=["新币狙击"])
app.include_router(data_router, prefix="/api/data", tags=["数据透明"])
app.include_router(sentiment_router, prefix="/api/sentiment", tags=["市场热度分析"])
app.include_router(solana_dex_router, prefix="/api/solana-dex", tags=["Solana DEX"])
app.include_router(bridge_router, prefix="/api/bridge", tags=["跨链桥"])
app.include_router(flashbots_router, prefix="/api/flashbots", tags=["Flashbots防抢跑"])

# 健康检查端点
@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "modules": ['cold_wallet', 'dex_aggregator', 'ai_recommendation', 'token_sniper', 'data_transparency', 'market_sentiment', 'solana_dex', 'bridge', 'flashbots']
    }

# 根路径
@app.get("/")
async def root():
    """根路径"""
    return {
        "message": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "modules": ['cold_wallet', 'dex_aggregator', 'ai_recommendation', 'token_sniper', 'data_transparency', 'market_sentiment', 'solana_dex', 'bridge', 'flashbots']
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
