"""
CryptoVault Pro API 主程序
"""
import uvicorn
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from config import get_settings
from utils.logger import logger
import os

# 导入各模块的路由
from modules.cold_wallet import router as cold_wallet_router
from modules.dex_aggregator import router as dex_router
from modules.ai_recommendation import router as ai_router
from modules.token_sniper import router as sniper_router
from modules.data_transparency import router as data_router

# 尝试导入可选模块
try:
    from modules.user_interface import router as ui_router
    UI_MODULE_AVAILABLE = True
except ImportError:
    logger.warning("user_interface模块未找到，跳过注册")
    UI_MODULE_AVAILABLE = False

try:
    from modules.ecosystem import router as ecosystem_router
    ECOSYSTEM_MODULE_AVAILABLE = True
except ImportError:
    logger.warning("ecosystem模块未找到，跳过注册")
    ECOSYSTEM_MODULE_AVAILABLE = False

# 获取配置
settings = get_settings()

# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG
)

# 挂载静态文件目录
app.mount("/static", StaticFiles(directory="static"), name="static")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)

# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """全局异常处理器"""
    logger.error(f"未处理的异常: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "服务器内部错误",
            "message": str(exc) if settings.DEBUG else "发生未知错误"
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """请求验证异常处理器"""
    logger.warning(f"请求验证失败: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "请求参数验证失败",
            "errors": exc.errors()
        }
    )

# 注册各模块路由
app.include_router(cold_wallet_router, prefix="/api/wallet", tags=["多链冷钱包"])
app.include_router(dex_router, prefix="/api/dex", tags=["DEX交易聚合"])
app.include_router(ai_router, prefix="/api/ai", tags=["AI智能推荐"])
app.include_router(sniper_router, prefix="/api/sniper", tags=["新币狙击"])
app.include_router(data_router, prefix="/api/data", tags=["数据透明"])

# 注册新增模块路由
try:
    from modules.market_sentiment import router as sentiment_router
    app.include_router(sentiment_router, prefix="/api/sentiment", tags=["市场热度分析"])
    logger.info("市场热度分析模块已注册")
except ImportError:
    logger.warning("market_sentiment模块未找到，跳过注册")

try:
    from modules.solana_dex import router as solana_dex_router
    app.include_router(solana_dex_router, prefix="/api/solana-dex", tags=["Solana DEX"])
    logger.info("Solana DEX模块已注册")
except ImportError:
    logger.warning("solana_dex模块未找到，跳过注册")

try:
    from modules.bridge import router as bridge_router
    app.include_router(bridge_router, prefix="/api/bridge", tags=["跨链桥"])
    logger.info("跨链桥模块已注册")
except ImportError:
    logger.warning("bridge模块未找到，跳过注册")

try:
    from modules.flashbots import router as flashbots_router
    app.include_router(flashbots_router, prefix="/api/flashbots", tags=["Flashbots防抢跑"])
    logger.info("Flashbots模块已注册")
except ImportError:
    logger.warning("flashbots模块未找到，跳过注册")

if UI_MODULE_AVAILABLE:
    app.include_router(ui_router, prefix="/api/ui", tags=["用户界面"])

if ECOSYSTEM_MODULE_AVAILABLE:
    app.include_router(ecosystem_router, prefix="/api/ecosystem", tags=["生态扩展"])

# 启动和关闭事件
@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    logger.info(f"{settings.APP_NAME} v{settings.APP_VERSION} 正在启动...")
    logger.info(f"监听地址: {settings.HOST}:{settings.PORT}")
    logger.info(f"调试模式: {settings.DEBUG}")
    
    # 启动后台任务（可选）
    try:
        from tasks.price_tracker import PriceTracker
        tracker = PriceTracker()
        # 启动定期追踪任务（每小时检查一次）
        asyncio.create_task(tracker.start_periodic_tracking(interval_minutes=60))
        logger.info("价格追踪任务已启动")
    except Exception as e:
        logger.warning(f"启动价格追踪任务失败: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭事件"""
    logger.info(f"{settings.APP_NAME} 正在关闭...")

@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "version": settings.APP_VERSION
    }

# 挂载静态文件目录
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

# 根路径重定向到静态页面
@app.get("/")
async def root():
    """根路径重定向到Web界面"""
    return {
        "message": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "ui": "/static/index.html"
    }

if __name__ == "__main__":
    import uvicorn
    # 修改主机地址为 0.0.0.0 以允许外部访问
    uvicorn.run(app, host="0.0.0.0", port=8000)
