from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from typing import Optional
from app.core.security import security
from app.models.user import User
from app.database import get_db

class AuthMiddleware:
    """认证中间件"""
    
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)
        
        # 检查是否需要认证
        if self._requires_auth(request):
            # 尝试从请求头获取Token
            token = self._extract_token(request)
            if not token:
                response = JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"detail": "Missing authentication token"}
                )
                await response(scope, receive, send)
                return
            
            # 验证Token
            try:
                payload = security.decode_token(token)
                # 在实际应用中，这里应该将用户信息添加到请求上下文中
            except HTTPException:
                response = JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"detail": "Invalid authentication token"}
                )
                await response(scope, receive, send)
                return

        await self.app(scope, receive, send)
    
    def _requires_auth(self, request: Request) -> bool:
        """检查请求是否需要认证"""
        # 排除认证和注册端点
        public_paths = ["/api/v1/auth/login", "/api/v1/auth/register", "/health", "/docs", "/redoc"]
        return not any(request.url.path.startswith(path) for path in public_paths)
    
    def _extract_token(self, request: Request) -> Optional[str]:
        """从请求中提取Token"""
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return None
        
        try:
            scheme, token = auth_header.split()
            if scheme.lower() != "bearer":
                return None
            return token
        except ValueError:
            return None