#!/usr/bin/env python3
"""
种子数据脚本
用于向数据库添加测试数据
"""

import sys
import os
from datetime import datetime, timedelta
from decimal import Decimal
import random

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import sessionmaker
from app.database import engine
from app.models.user import User, UserStatus, KYCStatus
from app.models.admin import Admin, AdminLevel
from app.models.level import UserLevel
from app.models.transaction import Transaction, TransactionType, TransactionStatus
from app.models.wallet import Wallet
from app.models.notification import Notification, NotificationType
from app.core.security import security

def seed_data():
    """添加种子数据"""
    # 创建数据库会话
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        print("添加种子数据")
        print("=" * 30)
        
        # 创建测试用户
        create_test_users(db)
        
        # 创建测试管理员
        create_test_admins(db)
        
        # 创建测试交易
        create_test_transactions(db)
        
        # 创建测试钱包
        create_test_wallets(db)
        
        # 创建测试通知
        create_test_notifications(db)
        
        print("种子数据添加完成")
        
    except Exception as e:
        print(f"添加种子数据时出现错误: {e}")
        db.rollback()
    finally:
        db.close()

def create_test_users(db):
    """创建测试用户"""
    print("创建测试用户...")
    
    # 获取用户等级
    levels = db.query(UserLevel).all()
    
    test_users = [
        {
            "username": "testuser1",
            "email": "test1@example.com",
            "real_name": "测试用户1",
            "phone": "+12345678901",
            "kyc_status": KYCStatus.APPROVED,
            "vip_level": 2,
            "account_balance": Decimal('15000.50'),
            "total_trading_volume": Decimal('125000'),
            "total_transactions": 42
        },
        {
            "username": "testuser2",
            "email": "test2@example.com",
            "real_name": "测试用户2",
            "phone": "+12345678902",
            "kyc_status": KYCStatus.PENDING,
            "vip_level": 1,
            "account_balance": Decimal('8500.75'),
            "total_trading_volume": Decimal('45000'),
            "total_transactions": 18
        },
        {
            "username": "testuser3",
            "email": "test3@example.com",
            "real_name": "测试用户3",
            "phone": "+12345678903",
            "kyc_status": KYCStatus.REJECTED,
            "vip_level": 0,
            "account_balance": Decimal('2500.00'),
            "total_trading_volume": Decimal('8500'),
            "total_transactions": 5
        }
    ]
    
    for user_data in test_users:
        # 检查用户是否已存在
        existing_user = db.query(User).filter(User.username == user_data["username"]).first()
        if existing_user:
            continue
        
        # 创建用户
        hashed_password = security.hash_password("Test123!")
        user = User(
            password_hash=hashed_password,
            email_verified=True,
            status=UserStatus.ACTIVE,
            referral_code=f"REF{random.randint(10000, 99999)}",
            membership_start_date=datetime.utcnow() - timedelta(days=random.randint(30, 365)),
            last_login_at=datetime.utcnow() - timedelta(hours=random.randint(1, 72)),
            **user_data
        )
        db.add(user)
    
    db.commit()
    print(f"创建了 {len(test_users)} 个测试用户")

def create_test_admins(db):
    """创建测试管理员"""
    print("创建测试管理员...")
    
    # 获取测试用户
    test_users = db.query(User).filter(User.username.like("testuser%")).all()
    
    if len(test_users) >= 2:
        # 创建普通管理员
        existing_admin = db.query(Admin).filter(Admin.user_id == test_users[0].id).first()
        if not existing_admin:
            admin1 = Admin(
                user_id=test_users[0].id,
                admin_level=AdminLevel.ADMIN,
                department="客服部",
                can_approve_kyc=True,
                can_ban_users=True,
                can_view_analytics=True
            )
            db.add(admin1)
        
        # 创建操作员
        existing_operator = db.query(Admin).filter(Admin.user_id == test_users[1].id).first()
        if not existing_operator:
            admin2 = Admin(
                user_id=test_users[1].id,
                admin_level=AdminLevel.OPERATOR,
                department="审核部",
                can_approve_kyc=True
            )
            db.add(admin2)
        
        db.commit()
        print("创建了 2 个测试管理员")

def create_test_transactions(db):
    """创建测试交易"""
    print("创建测试交易...")
    
    # 获取测试用户
    test_users = db.query(User).filter(User.username.like("testuser%")).all()
    
    transaction_types = list(TransactionType)
    transaction_statuses = list(TransactionStatus)
    
    for user in test_users:
        # 为每个用户创建3-5个交易
        for _ in range(random.randint(3, 5)):
            transaction = Transaction(
                user_id=user.id,
                transaction_type=random.choice(transaction_types),
                status=random.choice(transaction_statuses),
                amount=Decimal(random.uniform(100, 50000)),
                fee=Decimal(random.uniform(0, 100)),
                currency="USD",
                description=f"测试交易 {_ + 1}",
                created_at=datetime.utcnow() - timedelta(days=random.randint(1, 30))
            )
            db.add(transaction)
    
    db.commit()
    print("测试交易创建完成")

def create_test_wallets(db):
    """创建测试钱包"""
    print("创建测试钱包...")
    
    # 获取测试用户
    test_users = db.query(User).filter(User.username.like("testuser%")).all()
    
    currencies = ["USD", "EUR", "BTC", "ETH"]
    
    for user in test_users:
        # 为每个用户创建1-2个钱包
        for _ in range(random.randint(1, 2)):
            currency = random.choice(currencies)
            
            # 检查是否已存在相同货币的钱包
            existing_wallet = db.query(Wallet).filter(
                Wallet.user_id == user.id,
                Wallet.currency == currency
            ).first()
            
            if not existing_wallet:
                wallet = Wallet(
                    user_id=user.id,
                    currency=currency,
                    address=f"0x{random.randint(1000000000000000000000000000000000000000, 9999999999999999999999999999999999999999):x}",
                    balance=Decimal(random.uniform(0, 100000)),
                    is_active=True,
                    is_primary=(_ == 0)
                )
                db.add(wallet)
    
    db.commit()
    print("测试钱包创建完成")

def create_test_notifications(db):
    """创建测试通知"""
    print("创建测试通知...")
    
    # 获取测试用户
    test_users = db.query(User).filter(User.username.like("testuser%")).all()
    
    notification_types = list(NotificationType)
    
    for user in test_users:
        # 为每个用户创建2-3个通知
        for _ in range(random.randint(2, 3)):
            notification = Notification(
                user_id=user.id,
                notification_type=random.choice(notification_types),
                title=f"测试通知 {_ + 1}",
                content=f"这是给用户 {user.username} 的测试通知内容",
                is_read=random.choice([True, False]),
                is_important=random.choice([True, False]),
                send_in_app=True,
                created_at=datetime.utcnow() - timedelta(days=random.randint(1, 7))
            )
            db.add(notification)
    
    db.commit()
    print("测试通知创建完成")

if __name__ == "__main__":
    seed_data()