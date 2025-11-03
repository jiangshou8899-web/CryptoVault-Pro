from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List

from ..schemas.user import (
    UserRegisterRequest, UserLoginRequest, UserProfile, 
    UserUpdateRequest, UserListResponse, UserSearchQuery
)
from ..schemas.response import APIResponse, PaginatedResponse
from ..services.auth import AuthService
from ..services.user import UserService
from ..core.dependencies import get_db, get_current_user
from ..models.user import User

router = APIRouter(prefix="/api/v1/users", tags=["users"])

@router.get("/me", response_model=APIResponse[UserProfile])
async def get_current_user_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取当前用户资料"""
    user_profile = UserProfile.from_orm(current_user)
    return APIResponse(data=user_profile)

@router.put("/me", response_model=APIResponse[UserProfile])
async def update_current_user_profile(
    user_update: UserUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新当前用户资料"""
    try:
        updated_user = UserService.update_user(db, current_user.id, user_update)
        user_profile = UserProfile.from_orm(updated_user)
        return APIResponse(data=user_profile, message="用户资料更新成功")
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get("/{user_id}", response_model=APIResponse[UserProfile])
async def get_user_profile(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取指定用户资料（需要管理员权限）"""
    # 检查权限
    if current_user.id != user_id and not AuthService.has_permission(current_user, "user:read"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    user = UserService.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    user_profile = UserProfile.from_orm(user)
    return APIResponse(data=user_profile)

@router.get("/", response_model=APIResponse[PaginatedResponse[UserListResponse]])
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    search: UserSearchQuery = Depends(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户列表（需要管理员权限）"""
    if not AuthService.has_permission(current_user, "user:list"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    users, total = UserService.search_users(db, search, skip, limit)
    user_list = [UserListResponse.from_orm(user) for user in users]
    
    return APIResponse(
        data=PaginatedResponse(
            items=user_list,
            total=total,
            skip=skip,
            limit=limit
        )
    )

@router.delete("/{user_id}", response_model=APIResponse[None])
async def delete_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除用户（需要管理员权限）"""
    if not AuthService.has_permission(current_user, "user:delete"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    success = UserService.delete_user(db, user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    return APIResponse(message="用户删除成功")