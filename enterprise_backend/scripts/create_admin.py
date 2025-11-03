#!/usr/bin/env python3
"""
创建管理员脚本
用于创建新的管理员账户
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import sessionmaker
from app.database import engine
from app.models.user import User
from app.models.admin import Admin, AdminLevel
from app.core.security import security
from getpass import getpass

def create_admin():
    """创建管理员"""
    # 创建数据库会话
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        print("创建管理员账户")
        print("=" * 30)
        
        # 获取管理员信息
        username = input("用户名: ").strip()
        email = input("邮箱: ").strip()
        real_name = input("真实姓名: ").strip()
        department = input("部门: ").strip()
        
        # 选择管理员级别
        print("\n管理员级别:")
        print("1. OPERATOR (操作员)")
        print("2. MODERATOR (审核员)")
        print("3. ADMIN (管理员)")
        print("4. SUPER (超级管理员)")
        
        level_choice = input("请选择级别 (1-4, 默认为1): ").strip()
        level_map = {
            "1": AdminLevel.OPERATOR,
            "2": AdminLevel.MODERATOR,
            "3": AdminLevel.ADMIN,
            "4": AdminLevel.SUPER
        }
        admin_level = level_map.get(level_choice, AdminLevel.OPERATOR)
        
        # 获取密码
        while True:
            password = getpass("密码: ")
            confirm_password = getpass("确认密码: ")
            
            if password != confirm_password:
                print("密码不匹配，请重新输入")
                continue
            
            if len(password) < 8:
                print("密码长度至少8位，请重新输入")
                continue
            
            break
        
        # 检查用户名和邮箱是否已存在
        existing_user = db.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()
        
        if existing_user:
            print("错误: 用户名或邮箱已存在")
            return
        
        # 创建用户
        hashed_password = security.hash_password(password)
        user = User(
            username=username,
            email=email,
            password_hash=hashed_password,
            real_name=real_name,
            email_verified=True,
            kyc_status="APPROVED",
            status="ACTIVE"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        # 创建管理员记录
        admin = Admin(
            user_id=user.id,
            admin_level=admin_level,
            department=department,
            can_approve_kyc=admin_level in [AdminLevel.MODERATOR, AdminLevel.ADMIN, AdminLevel.SUPER],
            can_approve_payments=admin_level in [AdminLevel.ADMIN, AdminLevel.SUPER],
            can_ban_users=admin_level in [AdminLevel.ADMIN, AdminLevel.SUPER],
            can_manage_admins=admin_level == AdminLevel.SUPER,
            can_view_analytics=admin_level in [AdminLevel.MODERATOR, AdminLevel.ADMIN, AdminLevel.SUPER]
        )
        db.add(admin)
        db.commit()
        
        print(f"\n管理员创建成功!")
        print(f"用户ID: {user.id}")
        print(f"用户名: {username}")
        print(f"邮箱: {email}")
        print(f"管理员级别: {admin_level.value}")
        
    except Exception as e:
        print(f"创建管理员时出现错误: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_admin()