from pydantic import BaseModel
from typing import Optional, Any, Generic, TypeVar

T = TypeVar('T')

class UnifiedResponse(BaseModel, Generic[T]):
    """统一响应格式"""
    success: bool = True
    message: str = "操作成功"
    data: Optional[T] = None
    error_code: Optional[str] = None

class APIResponse(UnifiedResponse[T], Generic[T]):
    """API响应格式"""
    pass

class PaginationMeta(BaseModel):
    """分页元数据"""
    current_page: int
    page_size: int
    total_items: int
    total_pages: int

class PaginatedResponse(UnifiedResponse[T], Generic[T]):
    """分页响应格式"""
    meta: Optional[PaginationMeta] = None