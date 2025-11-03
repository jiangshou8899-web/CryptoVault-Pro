import logging
import time
from fastapi import Request
from fastapi.responses import Response

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("enterprise_backend")

class LoggingMiddleware:
    """日志中间件"""
    
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)
        
        # 记录请求开始时间
        start_time = time.time()
        
        # 记录请求信息
        logger.info(f"Request: {request.method} {request.url} - Client: {self._get_client_ip(request)}")
        
        # 处理响应
        async def log_response(status_code: int, headers: list, body: bytes):
            # 计算处理时间
            process_time = time.time() - start_time
            
            # 记录响应信息
            logger.info(
                f"Response: {status_code} - Process time: {process_time:.4f}s - "
                f"Method: {request.method} - URL: {request.url}"
            )
            
            # 发送响应
            await send({
                "type": "http.response.start",
                "status": status_code,
                "headers": headers,
            })
            await send({
                "type": "http.response.body",
                "body": body,
            })
        
        # 继续处理请求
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