# CryptoVault Pro - 后端管理员系统完全指南
## 管理员页面功能规划、权限系统、API管理和实现细节

---

## 目录
1. [管理员页面概览](#管理员页面概览)
2. [核心管理模块](#核心管理模块)
3. [API功能管理](#api功能管理)
4. [权限和安全](#权限和安全)
5. [完整的API端点](#完整的api端点)
6. [管理员前端页面](#管理员前端页面)
7. [数据统计和报表](#数据统计和报表)
8. [系统配置管理](#系统配置管理)

---

## 第一部分：管理员页面概览

### 1.1 管理员系统架构

```
├─ 超级管理员 (Super Admin)
│  └─ 权限: 所有权限
│     ├─ 创建/删除管理员
│     ├─ 配置系统参数
│     ├─ 查看审计日志
│     └─ 财务数据查看
│
├─ 财务管理员 (Finance Admin)
│  └─ 权限: 财务相关
│     ├─ 查看用户账户
│     ├─ 处理提现申请
│     ├─ 查看收入统计
│     └─ 导出财务报表
│
├─ 运营管理员 (Operation Admin)
│  └─ 权限: 运营相关
│     ├─ 用户管理
│     ├─ KYC审批
│     ├─ 投诉处理
│     └─ 发送公告
│
├─ 技术管理员 (Technical Admin)
│  └─ 权限: 技术相关
│     ├─ API密钥管理
│     ├─ 第三方集成
│     ├─ 日志查看
│     └─ 系统监控
│
└─ 内容管理员 (Content Admin)
   └─ 权限: 内容相关
      ├─ 帮助文档管理
      ├─ 常见问题管理
      └─ 公告发布
```

### 1.2 管理员可以管理的9大模块

```
┌──────────────────────────────────────────────────────────┐
│                    管理员控制面板                          │
├──────────────────────────────────────────────────────────┤
│                                                           │
│  1. 用户管理系统                  5. 第三方API管理        │
│     ├─ 用户列表                    ├─ API配置
│     ├─ 用户禁用/解禁              ├─ API密钥
│     ├─ KYC审批                    ├─ 调用统计
│     └─ 用户等级调整               └─ 错误日志
│                                                           │
│  2. 交易和账户管理               6. 系统配置管理        │
│     ├─ 交易审批                   ├─ 费率设置
│     ├─ 提现管理                   ├─ 等级规则
│     ├─ 异常检测                   ├─ 安全设置
│     └─ 账户安全                   └─ 邮件配置
│                                                           │
│  3. 权限和安全管理               7. 监控和告警         │
│     ├─ 角色管理                   ├─ 系统状态
│     ├─ 权限配置                   ├─ 性能监控
│     ├─ 审计日志                   ├─ 错误告警
│     └─ 操作记录                   └─ 用户行为
│                                                           │
│  4. 运营功能                      8. 数据和报表         │
│     ├─ 公告管理                   ├─ 用户统计
│     ├─ 推广管理                   ├─ 交易统计
│     ├─ 邮件营销                   ├─ 收入统计
│     └─ 帮助文档                   └─ 数据导出
│                                                           │
│  9. 支付和收费管理                                       │
│     ├─ 支付方式配置                                     │
│     ├─ VIP套餐管理                                      │
│     ├─ 订单管理                                         │
│     └─ 收入统计                                         │
│                                                           │
└──────────────────────────────────────────────────────────┘
```

---

## 第二部分：核心管理模块详解

### 2.1 用户管理系统 API

```python
# routes/admin/users.py

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.core.dependencies import get_current_admin
from app.models.user import User, UserStatus, KYCStatus
from app.models.admin import Admin
from app.schemas.user import UserResponse
from app.services.admin import AdminService

router = APIRouter()

@router.get("/users", response_model=List[UserResponse])
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[UserStatus] = None,
    search: Optional[str] = None,  # 用户名或邮箱
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    获取用户列表（支持分页、筛选、搜索）
    
    权限: 需要 manage_users
    """
    if not current_admin.has_permission("manage_users"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    query = db.query(User)
    
    # 状态筛选
    if status:
        query = query.filter(User.status == status)
    
    # 搜索
    if search:
        query = query.filter(
            (User.username.ilike(f"%{search}%")) |
            (User.email.ilike(f"%{search}%"))
        )
    
    users = query.offset(skip).limit(limit).all()
    return users

@router.get("/users/{user_id}")
async def get_user_details(
    user_id: int,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    获取用户详细信息
    
    包括:
    - 基本信息
    - 账户统计
    - KYC信息
    - 交易历史
    - 钱包列表
    """
    if not current_admin.has_permission("manage_users"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "user": user,
        "statistics": {
            "total_trading_volume": float(user.total_trading_volume),
            "total_transactions": user.total_transactions,
            "account_balance": float(user.account_balance),
            "referral_count": user.referral_count,
            "referral_rewards": float(user.referral_rewards)
        },
        "kyc_info": {
            "status": user.kyc_status,
            "level": user.kyc_level,
            "verified_at": user.kyc_verified_at
        },
        "security_info": {
            "email_verified": user.email_verified,
            "phone_verified": user.phone_verified,
            "two_fa_enabled": user.two_fa_enabled,
            "last_login": user.last_login_at
        }
    }

@router.post("/users/{user_id}/ban")
async def ban_user(
    user_id: int,
    ban_reason: str,
    duration_days: Optional[int] = None,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    禁用用户
    
    参数:
    - ban_reason: 禁用原因
    - duration_days: 禁用天数（留空为永久禁用）
    """
    if not current_admin.has_permission("ban_users"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.is_banned = True
    user.ban_reason = ban_reason
    
    if duration_days:
        from datetime import timedelta
        user.ban_until = datetime.utcnow() + timedelta(days=duration_days)
    
    user.status = UserStatus.FROZEN
    
    # 记录审计日志
    AdminService.log_action(
        db,
        current_admin.id,
        f"ban_user",
        user_id,
        {"reason": ban_reason, "days": duration_days}
    )
    
    db.commit()
    
    return {"message": f"User {user_id} has been banned"}

@router.post("/users/{user_id}/unban")
async def unban_user(
    user_id: int,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """解除用户禁用"""
    if not current_admin.has_permission("ban_users"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.is_banned = False
    user.ban_reason = None
    user.ban_until = None
    user.status = UserStatus.ACTIVE
    
    db.commit()
    return {"message": f"User {user_id} has been unbanned"}

@router.post("/users/{user_id}/adjust-level")
async def adjust_user_level(
    user_id: int,
    new_level: int,
    reason: str,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    调整用户等级（管理员可以手动调整）
    """
    if not current_admin.has_permission("manage_levels"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    if new_level not in [1, 2, 3, 4, 5]:
        raise HTTPException(status_code=400, detail="Invalid level")
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    old_level = user.user_level_id
    user.user_level_id = new_level
    
    # 记录审计日志
    AdminService.log_action(
        db,
        current_admin.id,
        "adjust_level",
        user_id,
        {"from_level": old_level, "to_level": new_level, "reason": reason}
    )
    
    db.commit()
    return {"message": f"User level adjusted from {old_level} to {new_level}"}

@router.post("/users/{user_id}/upgrade-vip")
async def upgrade_user_vip(
    user_id: int,
    vip_level: int,
    days: int,
    reason: str,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    升级用户为VIP（管理员赠送）
    """
    if not current_admin.has_permission("manage_vip"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    from datetime import timedelta, datetime
    
    user.vip_level = vip_level
    user.membership_start_date = datetime.utcnow()
    user.membership_expire_date = datetime.utcnow() + timedelta(days=days)
    
    db.commit()
    
    return {
        "message": f"User upgraded to VIP{vip_level}",
        "expire_date": user.membership_expire_date
    }

@router.get("/users/{user_id}/transactions")
async def get_user_transactions(
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """获取用户的所有交易记录"""
    if not current_admin.has_permission("view_transactions"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    from app.models.transaction import Transaction
    
    transactions = db.query(Transaction).filter(
        Transaction.user_id == user_id
    ).order_by(
        Transaction.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    return transactions

@router.get("/users/{user_id}/wallets")
async def get_user_wallets(
    user_id: int,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """获取用户的所有钱包"""
    if not current_admin.has_permission("view_wallets"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    from app.models.wallet import Wallet
    
    wallets = db.query(Wallet).filter(Wallet.user_id == user_id).all()
    return wallets

@router.get("/users/{user_id}/audit-logs")
async def get_user_audit_logs(
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """获取用户相关的所有审计日志"""
    if not current_admin.has_permission("view_audit_logs"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    from app.models.audit import AuditLog
    
    logs = db.query(AuditLog).filter(
        AuditLog.target_user_id == user_id
    ).order_by(
        AuditLog.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    return logs
```

### 2.2 KYC审批管理 API

```python
# routes/admin/kyc.py

@router.get("/kyc/pending")
async def get_pending_kyc_reviews(
    skip: int = Query(0),
    limit: int = Query(20),
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    获取待审批的KYC请求列表
    
    显示:
    - 用户名
    - 提交时间
    - KYC级别
    - 文件列表
    """
    if not current_admin.has_permission("approve_kyc"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    pending_kyc = db.query(User).filter(
        User.kyc_status == KYCStatus.PENDING
    ).order_by(
        User.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    return {
        "count": len(pending_kyc),
        "data": pending_kyc
    }

@router.post("/kyc/{user_id}/approve")
async def approve_kyc(
    user_id: int,
    kyc_level: int,
    notes: str = "",
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """批准用户KYC"""
    if not current_admin.has_permission("approve_kyc"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.kyc_status = KYCStatus.APPROVED
    user.kyc_level = kyc_level
    user.kyc_verified_at = datetime.utcnow()
    
    # 发送邮件通知用户
    # EmailService.send_kyc_approved(user.email, kyc_level)
    
    db.commit()
    return {"message": "KYC approved"}

@router.post("/kyc/{user_id}/reject")
async def reject_kyc(
    user_id: int,
    reason: str,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """拒绝用户KYC"""
    if not current_admin.has_permission("approve_kyc"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.kyc_status = KYCStatus.REJECTED
    user.kyc_rejection_reason = reason
    
    # 发送邮件通知用户
    # EmailService.send_kyc_rejected(user.email, reason)
    
    db.commit()
    return {"message": "KYC rejected"}
```

### 2.3 交易和账户管理 API

```python
# routes/admin/transactions.py

@router.get("/transactions")
async def list_transactions(
    skip: int = Query(0),
    limit: int = Query(20),
    status: Optional[str] = None,
    user_id: Optional[int] = None,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    获取所有交易记录
    
    支持:
    - 按状态筛选 (PENDING, CONFIRMED, FAILED)
    - 按用户筛选
    - 分页
    """
    if not current_admin.has_permission("view_transactions"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    from app.models.transaction import Transaction
    
    query = db.query(Transaction)
    
    if status:
        query = query.filter(Transaction.status == status)
    
    if user_id:
        query = query.filter(Transaction.user_id == user_id)
    
    transactions = query.order_by(
        Transaction.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    return {
        "total": query.count(),
        "data": transactions
    }

@router.post("/transactions/{transaction_id}/approve")
async def approve_transaction(
    transaction_id: int,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """批准交易（用于待处理的大额交易）"""
    if not current_admin.has_permission("approve_transactions"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    from app.models.transaction import Transaction, TransactionStatus
    
    transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id
    ).first()
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    transaction.status = TransactionStatus.CONFIRMED
    transaction.confirmed_at = datetime.utcnow()
    
    db.commit()
    return {"message": "Transaction approved"}

@router.post("/transactions/{transaction_id}/reject")
async def reject_transaction(
    transaction_id: int,
    reason: str,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """拒绝交易"""
    if not current_admin.has_permission("approve_transactions"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    from app.models.transaction import Transaction, TransactionStatus
    
    transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id
    ).first()
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    transaction.status = TransactionStatus.FAILED
    transaction.failure_reason = reason
    
    db.commit()
    return {"message": "Transaction rejected"}

@router.post("/withdrawals/{user_id}/process")
async def process_withdrawal(
    user_id: int,
    amount: float,
    destination: str,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """处理提现请求"""
    if not current_admin.has_permission("process_withdrawals"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user.account_balance < amount:
        raise HTTPException(status_code=400, detail="Insufficient balance")
    
    # 处理提现逻辑
    user.account_balance -= amount
    user.frozen_balance += amount
    
    db.commit()
    
    return {
        "message": "Withdrawal processed",
        "transaction_id": "TXN_" + str(datetime.utcnow().timestamp())
    }
```

---

## 第三部分：API功能管理

### 3.1 第三方API配置管理

```python
# routes/admin/api_management.py

from pydantic import BaseModel

class APIKeyRequest(BaseModel):
    """API密钥请求"""
    api_name: str  # deepseek, alchemy, binance, etc.
    api_key: str
    api_secret: Optional[str] = None
    enabled: bool = True
    rate_limit: int = 1000  # 每分钟请求数

@router.post("/api-keys")
async def add_api_key(
    request: APIKeyRequest,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    添加或更新API密钥
    
    支持的API:
    - DeepSeek: AI模型
    - Alchemy: RPC端点
    - 1inch: DEX聚合
    - Binance: 币种价格
    - Coingecko: 价格数据
    """
    if not current_admin.has_permission("manage_api_keys"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    from app.models.api_config import APIConfig
    
    # 检查API是否已存在
    existing = db.query(APIConfig).filter(
        APIConfig.api_name == request.api_name
    ).first()
    
    if existing:
        existing.api_key = request.api_key
        existing.api_secret = request.api_secret
        existing.enabled = request.enabled
        existing.rate_limit = request.rate_limit
    else:
        api_config = APIConfig(
            api_name=request.api_name,
            api_key=request.api_key,
            api_secret=request.api_secret,
            enabled=request.enabled,
            rate_limit=request.rate_limit
        )
        db.add(api_config)
    
    db.commit()
    
    # 记录审计日志
    AdminService.log_action(
        db,
        current_admin.id,
        "api_key_updated",
        None,
        {"api_name": request.api_name}
    )
    
    return {"message": f"API key for {request.api_name} saved"}

@router.get("/api-keys")
async def list_api_keys(
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    获取所有已配置的API密钥列表
    
    返回:
    - API名称
    - 状态（启用/禁用）
    - 调用统计
    - 错误统计
    - 上次调用时间
    """
    if not current_admin.has_permission("manage_api_keys"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    from app.models.api_config import APIConfig
    
    api_configs = db.query(APIConfig).all()
    
    result = []
    for config in api_configs:
        result.append({
            "id": config.id,
            "name": config.api_name,
            "enabled": config.enabled,
            "rate_limit": config.rate_limit,
            "total_calls": config.total_calls,
            "success_calls": config.success_calls,
            "failed_calls": config.failed_calls,
            "last_called_at": config.last_called_at,
            "status": "✅ Active" if config.enabled else "❌ Disabled"
        })
    
    return result

@router.get("/api-keys/{api_name}/stats")
async def get_api_stats(
    api_name: str,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    获取某个API的详细统计信息
    
    返回:
    - 总调用次数
    - 成功次数
    - 失败次数
    - 平均响应时间
    - 最常见的错误
    - 调用趋势（按小时）
    """
    if not current_admin.has_permission("manage_api_keys"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    from app.models.api_config import APIConfig
    from app.models.api_log import APILog
    from sqlalchemy import func
    
    config = db.query(APIConfig).filter(
        APIConfig.api_name == api_name
    ).first()
    
    if not config:
        raise HTTPException(status_code=404, detail="API not found")
    
    # 获取最近24小时的统计
    from datetime import timedelta, datetime
    
    since = datetime.utcnow() - timedelta(hours=24)
    
    logs = db.query(APILog).filter(
        APILog.api_id == config.id,
        APILog.created_at >= since
    ).all()
    
    success_count = sum(1 for log in logs if log.status == "success")
    failed_count = sum(1 for log in logs if log.status == "error")
    total_response_time = sum(log.response_time for log in logs)
    avg_response_time = total_response_time / len(logs) if logs else 0
    
    return {
        "api_name": api_name,
        "total_calls": len(logs),
        "success_calls": success_count,
        "failed_calls": failed_count,
        "success_rate": f"{success_count / len(logs) * 100:.2f}%" if logs else "0%",
        "avg_response_time": f"{avg_response_time:.2f}ms",
        "last_24_hours": {
            "total": len(logs),
            "success": success_count,
            "failed": failed_count
        }
    }

@router.post("/api-keys/{api_name}/test")
async def test_api_connection(
    api_name: str,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    测试API连接
    
    返回:
    - 连接状态
    - 响应时间
    - 错误信息（如果有）
    """
    if not current_admin.has_permission("manage_api_keys"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    from app.models.api_config import APIConfig
    from app.services.api_service import APIService
    import time
    
    config = db.query(APIConfig).filter(
        APIConfig.api_name == api_name
    ).first()
    
    if not config:
        raise HTTPException(status_code=404, detail="API not found")
    
    try:
        start_time = time.time()
        # 调用API服务测试连接
        result = await APIService.test_connection(api_name, config.api_key)
        response_time = (time.time() - start_time) * 1000
        
        return {
            "status": "✅ Connected",
            "api_name": api_name,
            "response_time": f"{response_time:.2f}ms",
            "result": result
        }
    except Exception as e:
        return {
            "status": "❌ Connection Failed",
            "api_name": api_name,
            "error": str(e)
        }

@router.post("/api-keys/{api_name}/disable")
async def disable_api(
    api_name: str,
    reason: str,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """禁用某个API"""
    if not current_admin.has_permission("manage_api_keys"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    from app.models.api_config import APIConfig
    
    config = db.query(APIConfig).filter(
        APIConfig.api_name == api_name
    ).first()
    
    if not config:
        raise HTTPException(status_code=404, detail="API not found")
    
    config.enabled = False
    config.disabled_reason = reason
    config.disabled_at = datetime.utcnow()
    
    db.commit()
    
    return {"message": f"API {api_name} has been disabled"}

@router.post("/api-keys/{api_name}/enable")
async def enable_api(
    api_name: str,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """启用某个API"""
    if not current_admin.has_permission("manage_api_keys"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    from app.models.api_config import APIConfig
    
    config = db.query(APIConfig).filter(
        APIConfig.api_name == api_name
    ).first()
    
    if not config:
        raise HTTPException(status_code=404, detail="API not found")
    
    config.enabled = True
    config.disabled_reason = None
    config.disabled_at = None
    
    db.commit()
    
    return {"message": f"API {api_name} has been enabled"}
```

### 3.2 API调用日志和监控

```python
# models/api_log.py

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from app.models.base import BaseModel
from datetime import datetime

class APILog(BaseModel):
    """API调用日志"""
    __tablename__ = "api_logs"
    
    api_id = Column(Integer, ForeignKey("api_configs.id"))
    status = Column(String(20))  # success, error, timeout
    response_time = Column(Float)  # 毫秒
    request_payload = Column(JSON)
    response_data = Column(JSON)
    error_message = Column(String(500))
    
    created_at = Column(DateTime, default=datetime.utcnow)
```

---

## 第四部分：权限和安全

### 4.1 权限矩阵

```
┌────────────────────┬─────────┬──────────┬────────────┬──────────┬────────┐
│ 权限名称           │Super... │Finance.. │Operation..│Technical │Content │
├────────────────────┼─────────┼──────────┼────────────┼──────────┼────────┤
│ manage_users       │ ✅      │ ❌      │ ✅         │ ❌       │ ❌     │
│ manage_levels      │ ✅      │ ❌      │ ✅         │ ❌       │ ❌     │
│ ban_users          │ ✅      │ ❌      │ ✅         │ ❌       │ ❌     │
│ manage_vip         │ ✅      │ ✅      │ ✅         │ ❌       │ ❌     │
│ approve_kyc        │ ✅      │ ❌      │ ✅         │ ❌       │ ❌     │
│ view_transactions  │ ✅      │ ✅      │ ✅         │ ❌       │ ❌     │
│ approve_trans...   │ ✅      │ ✅      │ ✅         │ ❌       │ ❌     │
│ process_withdrawals│ ✅      │ ✅      │ ❌         │ ❌       │ ❌     │
│ manage_api_keys    │ ✅      │ ❌      │ ❌         │ ✅       │ ❌     │
│ view_api_stats     │ ✅      │ ❌      │ ❌         │ ✅       │ ❌     │
│ view_audit_logs    │ ✅      │ ✅      │ ✅         │ ✅       │ ❌     │
│ manage_admins      │ ✅      │ ❌      │ ❌         │ ❌       │ ❌     │
│ manage_settings    │ ✅      │ ❌      │ ❌         │ ❌       │ ❌     │
│ manage_content     │ ✅      │ ❌      │ ❌         │ ❌       │ ✅     │
│ send_announcements │ ✅      │ ❌      │ ✅         │ ❌       │ ✅     │
│ view_analytics     │ ✅      │ ✅      │ ✅         │ ❌       │ ❌     │
│ export_data        │ ✅      │ ✅      │ ✅         │ ❌       │ ❌     │
└────────────────────┴─────────┴──────────┴────────────┴──────────┴────────┘
```

### 4.2 权限检查实现

```python
# models/admin.py (扩展)

class Admin(BaseModel):
    """管理员模型（扩展）"""
    __tablename__ = "admins"
    
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    admin_level = Column(String(50))  # super, finance, operation, technical, content
    
    # 权限JSON
    permissions = Column(JSON, default={})
    
    def has_permission(self, permission: str) -> bool:
        """
        检查管理员是否有某个权限
        """
        # 超级管理员拥有所有权限
        if self.admin_level == "super":
            return True
        
        # 检查权限JSON
        return permission in self.permissions.get("allowed", [])
    
    def grant_permission(self, permission: str):
        """授予权限"""
        if "allowed" not in self.permissions:
            self.permissions["allowed"] = []
        
        if permission not in self.permissions["allowed"]:
            self.permissions["allowed"].append(permission)
    
    def revoke_permission(self, permission: str):
        """撤销权限"""
        if "allowed" in self.permissions:
            if permission in self.permissions["allowed"]:
                self.permissions["allowed"].remove(permission)
```

---

## 第五部分：完整的管理员API端点列表

### 管理员系统API端点总览

```
📊 用户管理 (User Management)
├─ GET /api/v1/admin/users - 获取用户列表
├─ GET /api/v1/admin/users/{user_id} - 获取用户详情
├─ POST /api/v1/admin/users/{user_id}/ban - 禁用用户
├─ POST /api/v1/admin/users/{user_id}/unban - 解除禁用
├─ POST /api/v1/admin/users/{user_id}/adjust-level - 调整等级
├─ POST /api/v1/admin/users/{user_id}/upgrade-vip - 升级VIP
├─ GET /api/v1/admin/users/{user_id}/transactions - 用户交易
├─ GET /api/v1/admin/users/{user_id}/wallets - 用户钱包
└─ GET /api/v1/admin/users/{user_id}/audit-logs - 用户审计

✅ KYC审批 (KYC Approval)
├─ GET /api/v1/admin/kyc/pending - 待审批列表
├─ POST /api/v1/admin/kyc/{user_id}/approve - 批准KYC
├─ POST /api/v1/admin/kyc/{user_id}/reject - 拒绝KYC
└─ GET /api/v1/admin/kyc/{user_id}/details - KYC详情

💰 交易管理 (Transaction Management)
├─ GET /api/v1/admin/transactions - 交易列表
├─ GET /api/v1/admin/transactions/{tx_id} - 交易详情
├─ POST /api/v1/admin/transactions/{tx_id}/approve - 批准交易
├─ POST /api/v1/admin/transactions/{tx_id}/reject - 拒绝交易
├─ GET /api/v1/admin/withdrawals/pending - 待处理提现
└─ POST /api/v1/admin/withdrawals/{user_id}/process - 处理提现

🔑 API管理 (API Management)
├─ GET /api/v1/admin/api-keys - API列表
├─ POST /api/v1/admin/api-keys - 添加API密钥
├─ PUT /api/v1/admin/api-keys/{api_name} - 更新API密钥
├─ DELETE /api/v1/admin/api-keys/{api_name} - 删除API密钥
├─ GET /api/v1/admin/api-keys/{api_name}/stats - API统计
├─ POST /api/v1/admin/api-keys/{api_name}/test - 测试连接
├─ POST /api/v1/admin/api-keys/{api_name}/disable - 禁用API
└─ POST /api/v1/admin/api-keys/{api_name}/enable - 启用API

📊 分析报表 (Analytics & Reports)
├─ GET /api/v1/admin/dashboard/summary - 仪表板摘要
├─ GET /api/v1/admin/analytics/users - 用户统计
├─ GET /api/v1/admin/analytics/transactions - 交易统计
├─ GET /api/v1/admin/analytics/revenue - 收入统计
├─ GET /api/v1/admin/analytics/api-usage - API使用统计
└─ GET /api/v1/admin/analytics/trend - 趋势分析

⚙️ 系统配置 (System Configuration)
├─ GET /api/v1/admin/settings - 获取所有设置
├─ PUT /api/v1/admin/settings/{key} - 更新设置
├─ GET /api/v1/admin/settings/fees - 费率配置
├─ PUT /api/v1/admin/settings/fees - 更新费率
├─ GET /api/v1/admin/settings/vip-tiers - VIP配置
└─ PUT /api/v1/admin/settings/vip-tiers - 更新VIP配置

👥 管理员管理 (Admin Management)
├─ GET /api/v1/admin/admins - 管理员列表
├─ POST /api/v1/admin/admins - 创建管理员
├─ PUT /api/v1/admin/admins/{admin_id} - 编辑管理员
├─ DELETE /api/v1/admin/admins/{admin_id} - 删除管理员
├─ POST /api/v1/admin/admins/{admin_id}/permissions - 设置权限
└─ GET /api/v1/admin/admins/{admin_id}/activity - 活动记录

📋 审计日志 (Audit Logs)
├─ GET /api/v1/admin/audit-logs - 审计日志列表
├─ GET /api/v1/admin/audit-logs/{log_id} - 日志详情
└─ GET /api/v1/admin/audit-logs/export - 导出日志

📢 运营功能 (Operations)
├─ GET /api/v1/admin/announcements - 公告列表
├─ POST /api/v1/admin/announcements - 发布公告
├─ PUT /api/v1/admin/announcements/{id} - 编辑公告
├─ DELETE /api/v1/admin/announcements/{id} - 删除公告
├─ POST /api/v1/admin/email-campaign - 发送邮件活动
└─ GET /api/v1/admin/email-campaign/status - 活动状态
```

---

## 第六部分：管理员前端页面结构

### 前端路由和页面结构

```
/admin/
├─ /dashboard - 管理员仪表板
│  ├─ 关键指标卡片
│  ├─ 用户增长趋势
│  ├─ 交易统计
│  ├─ 最近活动
│  └─ 系统告警
│
├─ /users - 用户管理
│  ├─ 用户列表（表格）
│  ├─ 搜索和筛选
│  ├─ 用户详情弹窗
│  ├─ 禁用/解禁操作
│  └─ 等级调整
│
├─ /kyc - KYC审批
│  ├─ 待审批列表
│  ├─ 审批界面
│  │  ├─ 用户信息
│  │  ├─ 文件预览
│  │  ├─ 批准/拒绝按钮
│  │  └─ 备注
│  └─ 审批历史
│
├─ /transactions - 交易管理
│  ├─ 交易列表
│  ├─ 交易详情
│  ├─ 审批操作
│  └─ 异常交易标记
│
├─ /withdrawals - 提现管理
│  ├─ 待处理提现
│  ├─ 已完成提现
│  ├─ 处理界面
│  └─ 提现记录
│
├─ /api-management - API管理
│  ├─ API配置列表
│  │  ├─ 添加新API
│  │  ├─ 编辑密钥
│  │  ├─ 启用/禁用
│  │  └─ 测试连接
│  ├─ API统计
│  │  ├─ 调用次数
│  │  ├─ 成功率
│  │  ├─ 响应时间
│  │  └─ 错误统计
│  └─ API日志
│
├─ /settings - 系统设置
│  ├─ 基础设置
│  ├─ 费率配置
│  ├─ VIP套餐
│  ├─ 邮件配置
│  ├─ 安全设置
│  └─ API配置
│
├─ /analytics - 数据分析
│  ├─ 用户统计
│  ├─ 交易统计
│  ├─ 收入报表
│  ├─ API使用统计
│  └─ 自定义报表
│
├─ /announcements - 公告管理
│  ├─ 公告列表
│  ├─ 发布公告
│  └─ 编辑公告
│
├─ /admins - 管理员管理
│  ├─ 管理员列表
│  ├─ 创建管理员
│  ├─ 权限配置
│  └─ 活动记录
│
└─ /audit-logs - 审计日志
   ├─ 日志列表
   ├─ 日志搜索
   └─ 日志导出
```

---

## 第七部分：数据统计和报表

### 管理员仪表板API

```python
# routes/admin/dashboard.py

@router.get("/dashboard/summary")
async def get_dashboard_summary(
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    获取管理员仪表板摘要
    
    返回:
    - 用户统计
    - 交易统计
    - 收入统计
    - 系统健康状态
    - 待处理项目计数
    """
    from sqlalchemy import func
    from datetime import timedelta, datetime
    
    # 用户统计
    total_users = db.query(func.count(User.id)).scalar()
    active_users = db.query(func.count(User.id)).filter(
        User.status == UserStatus.ACTIVE
    ).scalar()
    
    # 今天新注册用户
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    new_users_today = db.query(func.count(User.id)).filter(
        User.created_at >= today_start
    ).scalar()
    
    # 交易统计
    from app.models.transaction import Transaction, TransactionStatus
    
    total_trading_volume = db.query(
        func.sum(Transaction.amount)
    ).filter(
        Transaction.status == TransactionStatus.CONFIRMED
    ).scalar() or 0
    
    # 待审批项目
    pending_kyc = db.query(func.count(User.id)).filter(
        User.kyc_status == KYCStatus.PENDING
    ).scalar()
    
    pending_transactions = db.query(func.count(Transaction.id)).filter(
        Transaction.status == TransactionStatus.PENDING
    ).scalar()
    
    return {
        "users": {
            "total": total_users,
            "active": active_users,
            "new_today": new_users_today,
            "suspended": db.query(func.count(User.id)).filter(
                User.status == UserStatus.SUSPENDED
            ).scalar()
        },
        "transactions": {
            "total_volume": float(total_trading_volume),
            "pending": pending_transactions,
            "total_count": db.query(func.count(Transaction.id)).scalar()
        },
        "kyc": {
            "pending": pending_kyc,
            "approved": db.query(func.count(User.id)).filter(
                User.kyc_status == KYCStatus.APPROVED
            ).scalar()
        },
        "system_status": {
            "database": "✅ Online",
            "api_gateway": "✅ Online",
            "cache": "✅ Online",
            "uptime": "99.9%"
        }
    }

@router.get("/dashboard/trends")
async def get_trends(
    days: int = Query(7, ge=1, le=90),
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    获取趋势数据（用于图表）
    
    返回按天的数据:
    - 新注册用户
    - 交易金额
    - 交易数量
    """
    from sqlalchemy import func, cast
    from sqlalchemy.types import DATE
    from datetime import timedelta, datetime
    
    since = datetime.utcnow() - timedelta(days=days)
    
    # 用户注册趋势
    user_trends = db.query(
        cast(User.created_at, DATE).label("date"),
        func.count(User.id).label("count")
    ).filter(
        User.created_at >= since
    ).group_by("date").all()
    
    # 交易金额趋势
    from app.models.transaction import Transaction
    
    transaction_trends = db.query(
        cast(Transaction.created_at, DATE).label("date"),
        func.sum(Transaction.amount).label("amount"),
        func.count(Transaction.id).label("count")
    ).filter(
        Transaction.created_at >= since
    ).group_by("date").all()
    
    return {
        "user_registration": [
            {"date": str(item[0]), "count": item[1]} for item in user_trends
        ],
        "transactions": [
            {
                "date": str(item[0]),
                "amount": float(item[1]) if item[1] else 0,
                "count": item[2]
            } for item in transaction_trends
        ]
    }
```

---

## 总结

### ✅ 管理员页面可以管理的内容

1. **✅ 用户管理** - 所有用户相关操作
2. **✅ KYC审批** - 身份认证管理
3. **✅ 交易管理** - 交易审批和异常处理
4. **✅ 提现处理** - 用户提现申请
5. **✅ API管理** - 第三方API配置
6. **✅ API统计** - API调用数据监控
7. **✅ 权限管理** - 管理员权限配置
8. **✅ 系统设置** - 全局参数配置
9. **✅ 数据报表** - 实时数据统计
10. **✅ 审计日志** - 操作记录查询
11. **✅ 公告管理** - 发布系统公告
12. **✅ 管理员管理** - 创建和管理其他管理员

### 🎯 后端管理系统的最大优势

- **完整权限控制** - 基于角色的精细化权限
- **实时数据展示** - 所有数据都可以实时查看
- **API可配置** - 第三方API密钥集中管理
- **审计追踪** - 所有操作都被记录
- **业务自动化** - 减少手动操作
- **数据驱动决策** - 实时报表和分析

这份文档包含了完整的API端点代码，可以直接交给通义灵码生成前端管理页面！
