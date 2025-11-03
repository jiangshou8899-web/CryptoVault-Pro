from enum import Enum
from typing import Optional, Any, Dict
from fastapi import HTTPException, status

class ErrorType(Enum):
    """错误类型枚举"""
    NETWORK_ERROR = "NETWORK_ERROR"
    AUTH_ERROR = "AUTH_ERROR"
    VALIDATION_ERROR = "VALIDATION_ERROR"
    SERVER_ERROR = "SERVER_ERROR"
    UNKNOWN_ERROR = "UNKNOWN_ERROR"

class AppError(Exception):
    """应用错误基类"""
    
    def __init__(
        self, 
        type: ErrorType, 
        message: str, 
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        details: Optional[Any] = None
    ):
        self.type = type
        self.message = message
        self.status_code = status_code
        self.details = details
        super().__init__(self.message)

class ErrorHandler:
    """统一错误处理器"""
    
    @staticmethod
    def handle_api_error(error: Exception) -> AppError:
        """处理API错误"""
        if isinstance(error, HTTPException):
            return AppError(
                ErrorType.SERVER_ERROR,
                error.detail,
                error.status_code
            )
        else:
            return AppError(
                ErrorType.UNKNOWN_ERROR,
                str(error),
                status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @staticmethod
    def create_error_response(error: AppError) -> Dict[str, Any]:
        """创建错误响应"""
        return {
            "success": False,
            "error": {
                "type": error.type.value,
                "message": error.message,
                "status_code": error.status_code,
                "details": error.details
            }
        }