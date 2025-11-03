import redis
import json
import pickle
from typing import Any, Optional
from app.core.config import settings
from functools import wraps
import hashlib

class CacheManager:
    """缓存管理器"""
    
    def __init__(self):
        self.redis_client = redis.from_url(settings.REDIS_URL)
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        try:
            value = self.redis_client.get(key)
            if value:
                return pickle.loads(value)
        except Exception:
            pass
        return None
    
    def set(self, key: str, value: Any, expire: int = 3600) -> bool:
        """设置缓存值"""
        try:
            serialized_value = pickle.dumps(value)
            result = self.redis_client.setex(key, expire, serialized_value)
            return result
        except Exception:
            return False
    
    def delete(self, key: str) -> bool:
        """删除缓存值"""
        try:
            result = self.redis_client.delete(key)
            return result > 0
        except Exception:
            return False
    
    def clear_pattern(self, pattern: str) -> int:
        """根据模式清除缓存"""
        try:
            keys = self.redis_client.keys(pattern)
            if keys:
                return self.redis_client.delete(*keys)
            return 0
        except Exception:
            return 0

# 创建缓存管理器实例
cache_manager = CacheManager()

def cache_result(expire: int = 3600):
    """缓存装饰器"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # 生成缓存键
            key_data = f"{func.__name__}:{str(args)}:{str(kwargs)}"
            cache_key = hashlib.md5(key_data.encode()).hexdigest()
            
            # 尝试从缓存获取结果
            cached_result = cache_manager.get(cache_key)
            if cached_result is not None:
                return cached_result
            
            # 执行函数并缓存结果
            result = func(*args, **kwargs)
            cache_manager.set(cache_key, result, expire)
            return result
        return wrapper
    return decorator