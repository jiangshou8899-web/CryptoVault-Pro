from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum

class AdminLevel(str, Enum):
    SUPER = "SUPER"
    ADMIN = "ADMIN"
    MODERATOR = "MODERATOR"
    OPERATOR = "OPERATOR"

class AdminLoginRequest(BaseModel):
    """管理员登录请求"""
    username: str
    password: str

class AdminCreateRequest(BaseModel):
    user_id: int
    admin_level: AdminLevel
    permissions: List[str]
    department: Optional[str] = None

class AdminUpdateRequest(BaseModel):
    admin_level: Optional[AdminLevel] = None
    permissions: Optional[List[str]] = None
    department: Optional[str] = None
    can_approve_kyc: Optional[bool] = None
    can_approve_payments: Optional[bool] = None
    can_ban_users: Optional[bool] = None
    can_manage_admins: Optional[bool] = None
    can_view_analytics: Optional[bool] = None

class AdminProfile(BaseModel):
    id: int
    user_id: int
    admin_level: AdminLevel
    total_operations: int
    department: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class AuditLogEntry(BaseModel):
    id: int
    admin_id: Optional[int]
    action: str
    target_user_id: Optional[int]
    changes: Optional[dict]
    ip_address: Optional[str]
    user_agent: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class BanUserRequest(BaseModel):
    user_id: int
    reason: str
    days: int

class KYCApprovalRequest(BaseModel):
    user_id: int
    approved: bool

class PermissionCreateRequest(BaseModel):
    resource: str
    action: str
    description: Optional[str] = None

class RoleCreateRequest(BaseModel):
    name: str
    description: Optional[str] = None
    permissions: List[str]

class AuditLogResponse(AuditLogEntry):
    """审计日志响应"""
    pass

class SystemStatsResponse(BaseModel):
    """系统统计信息响应"""
    total_users: int
    total_transactions: int
    total_volume: float
    pending_kyc: int
    pending_support: int
    active_sessions: int
    system_uptime: int