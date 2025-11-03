from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class BaseSchema(BaseModel):
    """基础Schema"""
    pass

class TimestampSchema(BaseSchema):
    """时间戳Schema"""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class ResponseSchema(BaseSchema):
    """响应Schema"""
    message: str
    status: str = "success"