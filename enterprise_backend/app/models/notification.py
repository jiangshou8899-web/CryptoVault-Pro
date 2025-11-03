from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .base import BaseModel

class NotificationType(str, enum.Enum):
    SYSTEM = "SYSTEM"
    TRANSACTION = "TRANSACTION"
    SECURITY = "SECURITY"
    PROMOTION = "PROMOTION"

class Notification(BaseModel):
    __tablename__ = "notifications"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    notification_type = Column(String(50), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    
    # 状态
    is_read = Column(Boolean, default=False)
    is_important = Column(Boolean, default=False)
    
    # 渠道
    send_email = Column(Boolean, default=False)
    send_sms = Column(Boolean, default=False)
    send_in_app = Column(Boolean, default=True)
    
    # 时间戳
    sent_at = Column(DateTime, default=datetime.utcnow)
    read_at = Column(DateTime, nullable=True)
    
    # 关系
    user = relationship("User", back_populates="notifications")