from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from typing import Dict, Optional
from collections import defaultdict
from time import time
from app.core.config import settings

class RateLimitMiddleware:
    """限流中间件"""
    
    def __init__(self, app):
        self.app = app
        self.requests: Dict[str, list] = defaultdict(list)
        self.limit = settings.RATE_LIMIT_PER_MINUTE
    
    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)
        
        # 获取客户端IP
        client_ip = self._get_client_ip(request)
        
        # 检查是否超过限流
        if self._is_rate_limited(client_ip):
            response = JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": "Too many requests"}
            )
            await response(scope, receive, send)
            return
        
        # 记录请求
        self._record_request(client_ip)
        
        await self.app(scope, receive, send)
    
    def _get_client_ip(self, request: Request) -> str:
        """获取客户端IP地址"""
        # 检查X-Forwarded-For头（如果有反向代理）
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        # 检查X-Real-IP头
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        # 使用客户端地址
        return request.client.host if request.client else "unknown"
    
    def _is_rate_limited(self, client_ip: str) -> bool:
        """检查是否超过限流"""
        now = time()
        # 清理一分钟前的请求记录
        self.requests[client_ip] = [
            req_time for req_time in self.requests[client_ip] 
            if now - req_time < 60
        ]
        
        # 检查是否超过限制
        return len(self.requests[client_ip]) >= self.limit
    
    def _record_request(self, client_ip: str):
        """记录请求"""
        self.requests[client_ip].append(time())