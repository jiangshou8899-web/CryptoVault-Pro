"""
数据透明度服务模块
提供模块间数据流监控和可视化
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, List, Any
import json
import time
from datetime import datetime

router = APIRouter()

# 存储系统数据流
data_flow_registry = {}

# 存储模块间交互记录
module_interactions = {}

class DataTransparencyService:
    """数据透明度服务"""
    
    @staticmethod
    def register_data_flow(source_module: str, target_module: str, data_type: str, data: Any = None):
        """注册模块间数据流"""
        flow_id = f"{source_module}->{target_module}"
        
        if flow_id not in data_flow_registry:
            data_flow_registry[flow_id] = {
                "source": source_module,
                "target": target_module,
                "data_type": data_type,
                "count": 0,
                "last_updated": None,
                "samples": []
            }
        
        # 更新计数和时间
        data_flow_registry[flow_id]["count"] += 1
        data_flow_registry[flow_id]["last_updated"] = datetime.now().isoformat()
        
        # 保存数据样本（最多保存10个样本）
        if data is not None:
            sample = {
                "timestamp": datetime.now().isoformat(),
                "data": str(data)[:200]  # 限制数据大小
            }
            data_flow_registry[flow_id]["samples"].append(sample)
            if len(data_flow_registry[flow_id]["samples"]) > 10:
                data_flow_registry[flow_id]["samples"].pop(0)
    
    @staticmethod
    def register_module_interaction(module1: str, module2: str, interaction_type: str):
        """注册模块间交互"""
        interaction_key = f"{module1}<->{module2}"
        
        if interaction_key not in module_interactions:
            module_interactions[interaction_key] = {
                "modules": [module1, module2],
                "type": interaction_type,
                "count": 0,
                "last_interaction": None
            }
        
        module_interactions[interaction_key]["count"] += 1
        module_interactions[interaction_key]["last_interaction"] = datetime.now().isoformat()
    
    @staticmethod
    def get_data_flow_stats():
        """获取数据流统计"""
        return data_flow_registry
    
    @staticmethod
    def get_module_interactions():
        """获取模块交互统计"""
        return module_interactions

# 创建全局服务实例
transparency_service = DataTransparencyService()

@router.get("/data-flow")
async def get_data_flow():
    """获取数据流信息"""
    return {
        "status": "success",
        "data": transparency_service.get_data_flow_stats(),
        "timestamp": datetime.now().isoformat()
    }

@router.get("/module-interactions")
async def get_module_interactions():
    """获取模块交互信息"""
    return {
        "status": "success",
        "data": transparency_service.get_module_interactions(),
        "timestamp": datetime.now().isoformat()
    }

@router.get("/system-metrics")
async def get_system_metrics():
    """获取系统指标"""
    # 这里可以集成实际的系统监控数据
    return {
        "status": "success",
        "data": {
            "cpu_usage": "N/A",
            "memory_usage": "N/A",
            "disk_usage": "N/A",
            "network_io": "N/A"
        },
        "timestamp": datetime.now().isoformat()
    }

@router.post("/register-flow")
async def register_data_flow(source: str, target: str, data_type: str, data: dict = None):
    """注册数据流（供其他模块调用）"""
    try:
        transparency_service.register_data_flow(source, target, data_type, data)
        return {"status": "success", "message": "数据流已注册"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/register-interaction")
async def register_interaction(module1: str, module2: str, interaction_type: str):
    """注册模块交互（供其他模块调用）"""
    try:
        transparency_service.register_module_interaction(module1, module2, interaction_type)
        return {"status": "success", "message": "模块交互已注册"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))