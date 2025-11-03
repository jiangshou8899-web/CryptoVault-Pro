from typing import List, TypeVar, Generic, Optional
from pydantic import BaseModel

T = TypeVar('T')

class PaginationMeta(BaseModel):
    """分页元数据"""
    current_page: int
    page_size: int
    total_items: int
    total_pages: int

class PaginatedResponse(BaseModel, Generic[T]):
    """分页响应"""
    items: List[T]
    meta: PaginationMeta

class Pagination:
    """分页工具"""
    
    @staticmethod
    def paginate(items: List[T], page: int = 1, page_size: int = 20) -> PaginatedResponse[T]:
        """对项目列表进行分页"""
        # 计算总数和总页数
        total_items = len(items)
        total_pages = (total_items + page_size - 1) // page_size
        
        # 确保页码在有效范围内
        if page < 1:
            page = 1
        elif page > total_pages:
            page = total_pages
        
        # 计算分页索引
        start_index = (page - 1) * page_size
        end_index = start_index + page_size
        
        # 获取当前页的项目
        page_items = items[start_index:end_index]
        
        # 创建分页元数据
        meta = PaginationMeta(
            current_page=page,
            page_size=page_size,
            total_items=total_items,
            total_pages=total_pages
        )
        
        # 返回分页响应
        return PaginatedResponse(items=page_items, meta=meta)
    
    @staticmethod
    def paginate_query(query, page: int = 1, page_size: int = 20):
        """对SQLAlchemy查询进行分页"""
        # 计算总数
        total_items = query.count()
        total_pages = (total_items + page_size - 1) // page_size
        
        # 确保页码在有效范围内
        if page < 1:
            page = 1
        elif page > total_pages:
            page = total_pages
        
        # 应用分页
        page_items = query.offset((page - 1) * page_size).limit(page_size).all()
        
        # 创建分页元数据
        meta = PaginationMeta(
            current_page=page,
            page_size=page_size,
            total_items=total_items,
            total_pages=total_pages
        )
        
        # 返回分页响应
        return PaginatedResponse(items=page_items, meta=meta)