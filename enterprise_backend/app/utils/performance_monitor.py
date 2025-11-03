import time
import functools
from typing import Callable, Any
from app.utils.logger import logger

class PerformanceMonitor:
    """性能监控工具"""
    
    @staticmethod
    def monitor_execution_time(func: Callable) -> Callable:
        """装饰器：监控函数执行时间"""
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                execution_time = time.time() - start_time
                logger.info(f"函数 {func.__name__} 执行时间: {execution_time:.4f}秒")
                return result
            except Exception as e:
                execution_time = time.time() - start_time
                logger.error(f"函数 {func.__name__} 执行失败，耗时: {execution_time:.4f}秒，错误: {str(e)}")
                raise
        
        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                execution_time = time.time() - start_time
                logger.info(f"函数 {func.__name__} 执行时间: {execution_time:.4f}秒")
                return result
            except Exception as e:
                execution_time = time.time() - start_time
                logger.error(f"函数 {func.__name__} 执行失败，耗时: {execution_time:.4f}秒，错误: {str(e)}")
                raise
        
        # 根据函数是否为异步函数选择合适的包装器
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    @staticmethod
    def log_database_query(func: Callable) -> Callable:
        """装饰器：监控数据库查询"""
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                execution_time = time.time() - start_time
                logger.info(f"数据库查询 {func.__name__} 执行时间: {execution_time:.4f}秒")
                return result
            except Exception as e:
                execution_time = time.time() - start_time
                logger.error(f"数据库查询 {func.__name__} 执行失败，耗时: {execution_time:.4f}秒，错误: {str(e)}")
                raise
        
        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                execution_time = time.time() - start_time
                logger.info(f"数据库查询 {func.__name__} 执行时间: {execution_time:.4f}秒")
                return result
            except Exception as e:
                execution_time = time.time() - start_time
                logger.error(f"数据库查询 {func.__name__} 执行失败，耗时: {execution_time:.4f}秒，错误: {str(e)}")
                raise
        
        # 根据函数是否为异步函数选择合适的包装器
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper

# 为了防止循环导入，我们在需要时动态导入asyncio
import asyncio