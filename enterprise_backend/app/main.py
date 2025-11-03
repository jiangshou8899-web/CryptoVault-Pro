from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import (
    get_redoc_html,
    get_swagger_ui_html,
    get_swagger_ui_oauth2_redirect_html,
)
from fastapi.staticfiles import StaticFiles
import os
import asyncio

from .database import engine, Base
from .routes.api import router as api_router
from .routes.websocket import router as websocket_router
from .core.config import settings
from .middleware import AuthMiddleware, RateLimitMiddleware, LoggingMiddleware
from .utils.api_documentation import custom_openapi
from .tasks.blockchain_tasks import task_manager

# 创建数据库表
Base.metadata.create_all(bind=engine)

# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    description="企业级用户管理、认证和管理员系统",
    version=settings.VERSION,
    docs_url=None,  # 禁用默认的Swagger UI
    redoc_url=None,  # 禁用默认的ReDoc
)

# 设置自定义OpenAPI
app.openapi = lambda: custom_openapi(app)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 包含API路由
app.include_router(api_router)
app.include_router(websocket_router)

# 应用启动和关闭事件
@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    # 启动后台任务
    asyncio.create_task(task_manager.start())
    logger.info("应用已启动")

@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭事件"""
    # 停止后台任务
    await task_manager.stop()
    logger.info("应用已关闭")

# 自定义Swagger UI
@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui_html():
    return get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=app.title + " - Swagger UI",
        oauth2_redirect_url="/docs/oauth2-redirect",
        init_oauth=None,
    )

# Swagger UI OAuth2重定向
@app.get("/docs/oauth2-redirect", include_in_schema=False)
async def swagger_ui_redirect():
    return get_swagger_ui_oauth2_redirect_html()

# ReDoc文档
@app.get("/redoc", include_in_schema=False)
async def redoc_html():
    return get_redoc_html(
        openapi_url=app.openapi_url,
        title=app.title + " - ReDoc",
        redoc_js_url="https://cdn.jsdelivr.net/npm/redoc@next/bundles/redoc.standalone.js",
    )

@app.get("/")
async def root():
    """
    根路径
    
    返回应用基本信息，用于快速验证服务是否正常启动。
    
    Returns:
        dict: 包含应用名称、版本号和服务运行状态的信息
    """
    return {
        "message": "欢迎使用CryptoVault Pro企业管理系统", 
        "version": settings.VERSION,
        "status": "running"
    }

@app.get("/health")
async def health_check():
    """
    健康检查端点
    
    用于监控服务运行状态。
    
    Returns:
        dict: 服务健康状态信息
    """
    return {"status": "healthy", "service": "CryptoVault Pro Enterprise Management System"}

# API路由文档
@app.get("/api/docs", include_in_schema=False)
async def api_docs():
    """
    API文档入口
    
    重定向到Swagger UI文档页面。
    """
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title="CryptoVault Pro API文档",
        oauth2_redirect_url="/api/docs/oauth2-redirect"
    )

# 添加日志导入
import logging
logger = logging.getLogger(__name__)