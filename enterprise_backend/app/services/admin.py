from sqlalchemy.orm import Session
from app.models.admin import Admin
from app.models.user import User
from app.models.audit import AuditLog
from typing import Optional, List

class AdminService:
    """管理员服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_admin(self, admin_id: int) -> Optional[Admin]:
        """根据ID获取管理员"""
        return self.db.query(Admin).filter(Admin.id == admin_id).first()
    
    def get_admin_by_user_id(self, user_id: int) -> Optional[Admin]:
        """根据用户ID获取管理员"""
        return self.db.query(Admin).filter(Admin.user_id == user_id).first()
    
    def get_admins(self, skip: int = 0, limit: int = 100) -> List[Admin]:
        """获取管理员列表"""
        return self.db.query(Admin).offset(skip).limit(limit).all()
    
    def create_admin(self, user_id: int, admin_level: str, permissions: dict) -> Optional[Admin]:
        """创建管理员"""
        # 检查用户是否存在
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return None
        
        # 检查用户是否已经是管理员
        existing_admin = self.get_admin_by_user_id(user_id)
        if existing_admin:
            return None
        
        # 创建管理员对象
        import json
        db_admin = Admin(
            user_id=user_id,
            admin_level=admin_level,
            permissions=json.dumps(permissions)
        )
        
        # 添加到数据库
        self.db.add(db_admin)
        self.db.commit()
        self.db.refresh(db_admin)
        
        return db_admin
    
    def update_admin(self, admin_id: int, admin_data: dict) -> Optional[Admin]:
        """更新管理员"""
        db_admin = self.get_admin(admin_id)
        if not db_admin:
            return None
        
        # 更新管理员信息
        for field, value in admin_data.items():
            setattr(db_admin, field, value)
        
        self.db.commit()
        self.db.refresh(db_admin)
        
        return db_admin
    
    def delete_admin(self, admin_id: int) -> bool:
        """删除管理员"""
        db_admin = self.get_admin(admin_id)
        if not db_admin:
            return False
        
        self.db.delete(db_admin)
        self.db.commit()
        
        return True
    
    def log_admin_action(self, admin_id: int, action: str, target_user_id: Optional[int] = None, 
                        changes: Optional[str] = None, ip_address: Optional[str] = None, 
                        user_agent: Optional[str] = None) -> AuditLog:
        """记录管理员操作"""
        audit_log = AuditLog(
            admin_id=admin_id,
            action=action,
            target_user_id=target_user_id,
            changes=changes,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        self.db.add(audit_log)
        self.db.commit()
        self.db.refresh(audit_log)
        
        # 更新管理员操作计数
        admin = self.get_admin(admin_id)
        if admin:
            admin.total_operations += 1
            admin.last_operation_at = None
            self.db.commit()
        
        return audit_log
    
    def get_audit_logs(self, admin_id: Optional[int] = None, action: Optional[str] = None, 
                      skip: int = 0, limit: int = 100) -> List[AuditLog]:
        """获取审计日志"""
        query = self.db.query(AuditLog)
        
        if admin_id:
            query = query.filter(AuditLog.admin_id == admin_id)
        
        if action:
            query = query.filter(AuditLog.action == action)
        
        return query.offset(skip).limit(limit).all()

# 创建服务实例的工厂函数
def get_admin_service(db: Session):
    return AdminService(db)