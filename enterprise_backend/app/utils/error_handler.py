from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from typing import Dict, Any, Optional
from app.utils.logger import logger
import traceback

class AppException(Exception):
    """应用异常基类"""
    
    def __init__(self, message: str, error_code: str = "UNKNOWN_ERROR", status_code: int = 500):
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        super().__init__(self.message)

class UserException(AppException):
    """用户相关异常"""
    pass

class AuthException(AppException):
    """认证相关异常"""
    pass

class ValidationException(AppException):
    """验证相关异常"""
    pass

class NotFoundException(AppException):
    """未找到相关异常"""
    def __init__(self, message: str = "资源未找到"):
        super().__init__(message, "NOT_FOUND", 404)

class ConflictException(AppException):
    """冲突相关异常"""
    def __init__(self, message: str = "资源冲突"):
        super().__init__(message, "CONFLICT", 409)

class RateLimitException(AppException):
    """速率限制异常"""
    def __init__(self, message: str = "请求过于频繁"):
        super().__init__(message, "RATE_LIMIT_EXCEEDED", 429)

def create_error_response(
    message: str, 
    error_code: str, 
    status_code: int, 
    details: Optional[Dict[Any, Any]] = None
) -> Dict[str, Any]:
    """创建错误响应"""
    response = {
        "success": False,
        "error": {
            "code": error_code,
            "message": message,
            "status_code": status_code
        }
    }
    
    if details:
        response["error"]["details"] = details
    
    return response

async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """全局异常处理器"""
    logger.error(f"未处理的异常: {exc}", exc_info=True)
    
    # 根据异常类型返回不同的错误响应
    if isinstance(exc, AppException):
        return JSONResponse(
            status_code=exc.status_code,
            content=create_error_response(
                exc.message,
                exc.error_code,
                exc.status_code
            )
        )
    elif isinstance(exc, HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content=create_error_response(
                exc.detail,
                "HTTP_ERROR",
                exc.status_code
            )
        )
    else:
        # 未知异常
        return JSONResponse(
            status_code=500,
            content=create_error_response(
                "服务器内部错误",
                "INTERNAL_ERROR",
                500,
                {"traceback": traceback.format_exc()} if request.app.debug else None
            )
        )

def validation_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """验证异常处理器"""
    logger.warning(f"请求验证失败: {exc}")
    
    return JSONResponse(
        status_code=422,
        content=create_error_response(
            "请求参数验证失败",
            "VALIDATION_ERROR",
            422,
            {"details": str(exc)}
        )
    )