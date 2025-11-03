from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .base import BaseModel
from .user import User

class AdminLevel(str, enum.Enum):
    SUPER = "SUPER"
    ADMIN = "ADMIN"
    MODERATOR = "MODERATOR"
    OPERATOR = "OPERATOR"

class Admin(BaseModel):
    __tablename__ = "admins"
    
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    admin_level = Column(Enum(AdminLevel), default=AdminLevel.OPERATOR)
    
    # 权限配置
    permissions = Column(Text, nullable=True)  # JSON格式存储权限
    
    # 操作日志
    total_operations = Column(Integer, default=0)
    last_operation_at = Column(DateTime, nullable=True)
    
    # 审批权限
    can_approve_kyc = Column(Boolean, default=False)
    can_approve_payments = Column(Boolean, default=False)
    can_ban_users = Column(Boolean, default=False)
    can_manage_admins = Column(Boolean, default=False)
    can_view_analytics = Column(Boolean, default=False)
    
    # 部门
    department = Column(String(100), nullable=True)
    manager_id = Column(Integer, ForeignKey("admins.id"), nullable=True)
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    user = relationship("User")
    manager = relationship("Admin", remote_side=[id])
        
    def has_permission(self, permission: str) -> bool:
        """检查管理员是否具有特定权限"""
        # 简化实现 - 实际项目中应检查具体权限
        if permission == "manage_admins":
            return self.can_manage_admins
        elif permission == "ban_users":
            return self.can_ban_users
        elif permission == "approve_kyc":
            return self.can_approve_kyc
        elif permission == "approve_payments":
            return self.can_approve_payments
        elif permission == "view_analytics":
            return self.can_view_analytics
        return False