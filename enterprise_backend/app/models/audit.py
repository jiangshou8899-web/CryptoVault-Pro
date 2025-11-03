from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import BaseModel

class AuditLog(BaseModel):
    __tablename__ = "audit_logs"
    
    admin_id = Column(Integer, ForeignKey("admins.id"), nullable=True)
    action = Column(String(100), nullable=False, index=True)
    target_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    changes = Column(Text, nullable=True)  # JSON格式存储变更内容
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.now, index=True)
    
    # 关系
    admin = relationship("Admin")
    target_user = relationship("User")