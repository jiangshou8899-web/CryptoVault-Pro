"""
数据透明度模块
提供系统数据流监控和可视化功能
"""

from fastapi import APIRouter
from .service import router as service_router

# 创建主路由
router = APIRouter()

# 包含服务路由
router.include_router(service_router, prefix="/transparency", tags=["数据透明度"])

# 添加模块基本信息端点
@router.get("/")
async def get_module_info():
    """获取模块信息"""
    return {
        "module": "data_transparency",
        "version": "1.0.0",
        "description": "数据透明度模块，提供系统数据流监控和可视化功能",
        "status": "active"
    }


