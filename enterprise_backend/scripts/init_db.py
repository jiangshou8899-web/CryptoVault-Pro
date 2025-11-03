#!/usr/bin/env python3
"""
数据库初始化脚本
用于创建初始数据，如用户等级、权限等
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import sessionmaker
from app.database import engine, Base
from app.models.user import User, UserLevel
from app.models.admin import Admin, AdminLevel
from app.models.permission import Permission
from app.core.security import security
from decimal import Decimal

def init_database():
    """初始化数据库"""
    # 创建所有表
    Base.metadata.create_all(bind=engine)
    print("数据库表创建完成")
    
    # 创建数据库会话
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # 创建用户等级
        create_user_levels(db)
        
        # 创建初始权限
        create_permissions(db)
        
        # 创建超级管理员
        create_super_admin(db)
        
        print("数据库初始化完成")
    except Exception as e:
        print(f"初始化过程中出现错误: {e}")
        db.rollback()
    finally:
        db.close()

def create_user_levels(db):
    """创建用户等级"""
    levels_data = [
        {
            "name": "青铜会员",
            "level": 0,
            "description": "基础会员等级",
            "daily_withdrawal_limit": Decimal('10000'),
            "daily_trading_limit": Decimal('50000'),
            "transaction_fee_discount": Decimal('1.00'),  # 无折扣
            "priority_support": False,
            "referral_bonus_rate": Decimal('0.01')  # 1%推荐奖励
        },
        {
            "name": "白银会员",
            "level": 1,
            "description": "初级会员等级，需要交易量达到10万",
            "min_trading_volume": Decimal('100000'),
            "daily_withdrawal_limit": Decimal('50000'),
            "daily_trading_limit": Decimal('200000'),
            "transaction_fee_discount": Decimal('0.95'),  # 5%折扣
            "priority_support": False,
            "referral_bonus_rate": Decimal('0.02')  # 2%推荐奖励
        },
        {
            "name": "黄金会员",
            "level": 2,
            "description": "中级会员等级，需要交易量达到50万",
            "min_trading_volume": Decimal('500000'),
            "daily_withdrawal_limit": Decimal('200000'),
            "daily_trading_limit": Decimal('1000000'),
            "transaction_fee_discount": Decimal('0.90'),  # 10%折扣
            "priority_support": True,
            "referral_bonus_rate": Decimal('0.03')  # 3%推荐奖励
        },
        {
            "name": "铂金会员",
            "level": 3,
            "description": "高级会员等级，需要交易量达到200万",
            "min_trading_volume": Decimal('2000000'),
            "daily_withdrawal_limit": Decimal('1000000'),
            "daily_trading_limit": Decimal('5000000'),
            "transaction_fee_discount": Decimal('0.85'),  # 15%折扣
            "priority_support": True,
            "referral_bonus_rate": Decimal('0.04')  # 4%推荐奖励
        },
        {
            "name": "钻石会员",
            "level": 4,
            "description": "顶级会员等级，需要交易量达到1000万",
            "min_trading_volume": Decimal('10000000'),
            "daily_withdrawal_limit": Decimal('5000000'),
            "daily_trading_limit": Decimal('20000000'),
            "transaction_fee_discount": Decimal('0.80'),  # 20%折扣
            "priority_support": True,
            "exclusive_features": '["priority_processing", "dedicated_support"]',
            "referral_bonus_rate": Decimal('0.05')  # 5%推荐奖励
        }
    ]
    
    for level_data in levels_data:
        # 检查是否已存在
        existing_level = db.query(UserLevel).filter(UserLevel.level == level_data["level"]).first()
        if not existing_level:
            level = UserLevel(**level_data)
            db.add(level)
    
    db.commit()
    print("用户等级创建完成")

def create_permissions(db):
    """创建初始权限"""
    permissions_data = [
        {"resource": "users", "action": "read", "description": "查看用户信息"},
        {"resource": "users", "action": "update", "description": "更新用户信息"},
        {"resource": "users", "action": "ban", "description": "封禁用户"},
        {"resource": "admins", "action": "read", "description": "查看管理员信息"},
        {"resource": "admins", "action": "create", "description": "创建管理员"},
        {"resource": "admins", "action": "update", "description": "更新管理员"},
        {"resource": "admins", "action": "delete", "description": "删除管理员"},
        {"resource": "kyc", "action": "approve", "description": "审批KYC"},
        {"resource": "transactions", "action": "read", "description": "查看交易记录"},
        {"resource": "transactions", "action": "update", "description": "更新交易状态"},
        {"resource": "analytics", "action": "read", "description": "查看分析数据"},
        {"resource": "audit_logs", "action": "read", "description": "查看审计日志"}
    ]
    
    for perm_data in permissions_data:
        # 检查是否已存在
        existing_perm = db.query(Permission).filter(
            Permission.resource == perm_data["resource"],
            Permission.action == perm_data["action"]
        ).first()
        if not existing_perm:
            permission = Permission(**perm_data)
            db.add(permission)
    
    db.commit()
    print("权限创建完成")

def create_super_admin(db):
    """创建超级管理员"""
    # 检查是否已存在超级管理员
    existing_admin = db.query(Admin).filter(Admin.admin_level == AdminLevel.SUPER).first()
    if existing_admin:
        print("超级管理员已存在")
        return
    
    # 创建超级管理员用户
    hashed_password = security.hash_password("Admin123!")
    admin_user = User(
        username="superadmin",
        email="admin@cryptovault.pro",
        password_hash=hashed_password,
        real_name="超级管理员",
        email_verified=True,
        kyc_status="APPROVED",
        status="ACTIVE"
    )
    db.add(admin_user)
    db.commit()
    db.refresh(admin_user)
    
    # 创建超级管理员记录
    super_admin = Admin(
        user_id=admin_user.id,
        admin_level=AdminLevel.SUPER,
        permissions='{"all": true}',
        can_approve_kyc=True,
        can_approve_payments=True,
        can_ban_users=True,
        can_manage_admins=True,
        can_view_analytics=True,
        department="技术部"
    )
    db.add(super_admin)
    db.commit()
    
    print("超级管理员创建完成")
    print("用户名: superadmin")
    print("密码: Admin123!")
    print("请在首次登录后立即更改密码")

if __name__ == "__main__":
    init_database()