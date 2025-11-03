from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List

from ..schemas.admin import (
    AdminLoginRequest, AdminProfile, AdminCreateRequest, 
    AdminUpdateRequest, PermissionCreateRequest, RoleCreateRequest,
    AuditLogResponse, SystemStatsResponse, BanUserRequest
)
from ..schemas.response import APIResponse
from ..services.auth import AuthService
from ..services.admin import AdminService
from ..core.dependencies import get_db, get_current_admin
from ..models.admin import Admin
from ..utils.security import PasswordManager

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])

@router.post("/login", response_model=APIResponse[AdminProfile])
async def admin_login(
    request: AdminLoginRequest,
    db: Session = Depends(get_db)
):
    """管理员登录"""
    admin = AdminService.authenticate_admin(db, request.username, request.password)
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )
    
    # 生成访问令牌
    access_token = AuthService.create_access_token(
        data={"sub": str(admin.id), "type": "admin"}
    )
    
    admin_profile = AdminProfile.from_orm(admin)
    return APIResponse(
        data=admin_profile,
        message="登录成功"
    )

@router.post("/users/{user_id}/ban", response_model=APIResponse[dict])
async def ban_user(
    user_id: int,
    request: BanUserRequest,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """禁用用户"""
    # 检查权限
    if not AuthService.has_permission(current_admin, "user:ban"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    success = AdminService.ban_user(db, user_id, request.reason)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    return APIResponse(
        data={"success": True},
        message=f"用户 {user_id} 已被禁用"
    )

@router.post("/users/{user_id}/unban", response_model=APIResponse[dict])
async def unban_user(
    user_id: int,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """启用用户"""
    # 检查权限
    if not AuthService.has_permission(current_admin, "user:ban"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    success = AdminService.unban_user(db, user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    return APIResponse(
        data={"success": True},
        message=f"用户 {user_id} 已被启用"
    )

@router.get("/audit-logs", response_model=APIResponse[List[AuditLogResponse]])
async def get_audit_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """获取审计日志"""
    # 检查权限
    if not AuthService.has_permission(current_admin, "audit:read"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    logs = AdminService.get_audit_logs(db, skip, limit)
    return APIResponse(data=[AuditLogResponse.from_orm(log) for log in logs])

@router.get("/stats", response_model=APIResponse[SystemStatsResponse])
async def get_system_stats(
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """获取系统统计信息"""
    # 检查权限
    if not AuthService.has_permission(current_admin, "system:stats"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    stats = AdminService.get_system_stats(db)
    return APIResponse(data=stats)

@router.post("/admins", response_model=APIResponse[AdminProfile])
async def create_admin(
    admin_create: AdminCreateRequest,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """创建管理员"""
    # 检查权限
    if not AuthService.has_permission(current_admin, "admin:create"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    try:
        admin = AdminService.create_admin(db, admin_create)
        admin_profile = AdminProfile.from_orm(admin)
        return APIResponse(data=admin_profile, message="管理员创建成功")
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.put("/admins/{admin_id}", response_model=APIResponse[AdminProfile])
async def update_admin(
    admin_id: int,
    admin_update: AdminUpdateRequest,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """更新管理员"""
    # 检查权限
    if not AuthService.has_permission(current_admin, "admin:update"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    try:
        admin = AdminService.update_admin(db, admin_id, admin_update)
        if not admin:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="管理员不存在"
            )
        
        admin_profile = AdminProfile.from_orm(admin)
        return APIResponse(data=admin_profile, message="管理员更新成功")
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.delete("/admins/{admin_id}", response_model=APIResponse[None])
async def delete_admin(
    admin_id: int,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """删除管理员"""
    # 检查权限
    if not AuthService.has_permission(current_admin, "admin:delete"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    success = AdminService.delete_admin(db, admin_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="管理员不存在"
        )
    
    return APIResponse(message="管理员删除成功")

@router.post("/permissions", response_model=APIResponse[dict])
async def create_permission(
    permission_create: PermissionCreateRequest,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """创建权限"""
    # 检查权限
    if not AuthService.has_permission(current_admin, "permission:create"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    try:
        AdminService.create_permission(db, permission_create)
        return APIResponse(
            data={"success": True},
            message="权限创建成功"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/roles", response_model=APIResponse[dict])
async def create_role(
    role_create: RoleCreateRequest,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """创建角色"""
    # 检查权限
    if not AuthService.has_permission(current_admin, "role:create"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    try:
        AdminService.create_role(db, role_create)
        return APIResponse(
            data={"success": True},
            message="角色创建成功"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )