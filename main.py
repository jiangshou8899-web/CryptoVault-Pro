#!/usr/bin/env python3
"""
CryptoVault Pro 主应用文件
"""

import asyncio
import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import time

# 尝试导入psutil，如果失败则设置为None
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    psutil = None
    PSUTIL_AVAILABLE = False

# 导入配置和工具
from config import get_settings
from utils.logger import logger

# 获取配置
settings = get_settings()

# 记录应用启动时间
start_time = time.time()

# 存储各模块的引用和状态
loaded_modules = {}

# 创建 lifespan 事件处理器替代 on_event
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动事件
    logger.info(f"CryptoVault Pro API v{settings.APP_VERSION} 正在启动...")
    logger.info(f"监听地址: 0.0.0.0:{settings.PORT}")
    logger.info(f"调试模式: {settings.DEBUG}")
    
    # 启动后台任务
    try:
        from tasks.price_tracker import start_price_tracking
        asyncio.create_task(start_price_tracking())
        logger.info("价格追踪任务已启动")
    except Exception as e:
        logger.warning(f"启动价格追踪任务失败: {e}")
    
    yield
    
    # 关闭事件
    logger.info("正在关闭服务器...")

# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    description="企业级加密货币资产管理平台",
    version=settings.APP_VERSION,
    lifespan=lifespan
)

# 导入各功能模块
from modules.cold_wallet import router as cold_wallet_router
from modules.dex_aggregator import router as dex_router
from modules.ai_recommendation import router as ai_router
from modules.token_sniper import router as sniper_router
from modules.data_transparency import router as data_router
from modules.market_sentiment import router as sentiment_router

# 记录已加载模块
loaded_modules['cold_wallet'] = {'router': cold_wallet_router, 'status': 'loaded'}
loaded_modules['dex_aggregator'] = {'router': dex_router, 'status': 'loaded'}
loaded_modules['ai_recommendation'] = {'router': ai_router, 'status': 'loaded'}
loaded_modules['token_sniper'] = {'router': sniper_router, 'status': 'loaded'}
loaded_modules['data_transparency'] = {'router': data_router, 'status': 'loaded'}
loaded_modules['market_sentiment'] = {'router': sentiment_router, 'status': 'loaded'}

# 注册各模块路由
app.include_router(cold_wallet_router, prefix="/api/wallet", tags=["多链冷钱包"])
app.include_router(dex_router, prefix="/api/dex", tags=["DEX交易聚合"])
app.include_router(ai_router, prefix="/api/ai", tags=["AI智能推荐"])
app.include_router(sniper_router, prefix="/api/sniper", tags=["新币狙击"])
app.include_router(data_router, prefix="/api/data", tags=["数据透明"])
app.include_router(sentiment_router, prefix="/api/sentiment", tags=["市场热度分析"])

# 尝试导入可选模块
try:
    from modules.solana_dex import router as solana_dex_router
    app.include_router(solana_dex_router, prefix="/api/solana-dex", tags=["Solana DEX"])
    loaded_modules['solana_dex'] = {'router': solana_dex_router, 'status': 'loaded'}
    logger.info("Solana DEX模块已注册")
    solana_dex_available = True
except ImportError:
    loaded_modules['solana_dex'] = {'router': None, 'status': 'not_available'}
    logger.warning("Solana DEX模块未找到，跳过注册")
    solana_dex_available = False

try:
    from modules.bridge import router as bridge_router
    app.include_router(bridge_router, prefix="/api/bridge", tags=["跨链桥"])
    loaded_modules['bridge'] = {'router': bridge_router, 'status': 'loaded'}
    logger.info("跨链桥模块已注册")
    bridge_available = True
except ImportError:
    loaded_modules['bridge'] = {'router': None, 'status': 'not_available'}
    logger.warning("跨链桥模块未找到，跳过注册")
    bridge_available = False

try:
    from modules.flashbots import router as flashbots_router
    app.include_router(flashbots_router, prefix="/api/flashbots", tags=["Flashbots防抢跑"])
    loaded_modules['flashbots'] = {'router': flashbots_router, 'status': 'loaded'}
    logger.info("Flashbots模块已注册")
    flashbots_available = True
except ImportError:
    loaded_modules['flashbots'] = {'router': None, 'status': 'not_available'}
    logger.warning("Flashbots模块未找到，跳过注册")
    flashbots_available = False

# 添加静态文件服务
app.mount("/static", StaticFiles(directory="static"), name="static")

# 健康检查端点
@app.get("/health")
async def health_check():
    """健康检查"""
    # 获取系统资源使用情况
    if PSUTIL_AVAILABLE and psutil:
        cpu_percent = psutil.cpu_percent(interval=0.1)
        memory_info = psutil.virtual_memory()
        
        system_info = {
            "cpu_percent": cpu_percent,
            "memory_percent": memory_info.percent,
            "memory_used": memory_info.used,
            "memory_total": memory_info.total
        }
    else:
        system_info = {
            "cpu_percent": "N/A",
            "memory_percent": "N/A",
            "memory_used": "N/A",
            "memory_total": "N/A"
        }
    
    # 计算运行时间
    uptime_seconds = time.time() - start_time
    uptime_days = int(uptime_seconds // (24 * 3600))
    uptime_hours = int((uptime_seconds % (24 * 3600)) // 3600)
    uptime_minutes = int((uptime_seconds % 3600) // 60)
    
    # 构建模块列表
    modules = []
    for module_name, module_info in loaded_modules.items():
        if module_info['status'] == 'loaded':
            modules.append(module_name)
    
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "uptime": f"{uptime_days}天{uptime_hours}小时{uptime_minutes}分钟",
        "system": system_info,
        "modules": modules,
        "module_details": loaded_modules
    }

# 根路径 - 返回UI信息
@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "CryptoVault Pro API",
        "version": settings.APP_VERSION,
        "status": "running",
        "ui": "/static/index.html",
        "health_ui": "/health-ui"
    }

# 健康检查UI页面路由
@app.get("/health-ui", response_class=FileResponse)
async def health_ui():
    return FileResponse("static/health.html")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=settings.PORT, log_level="info")