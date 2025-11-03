from sqlalchemy.orm import Session
from app.models.notification import Notification
from app.models.user import User
from typing import Optional, List

class NotificationService:
    """通知服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_notification(self, notification_id: int) -> Optional[Notification]:
        """根据ID获取通知"""
        return self.db.query(Notification).filter(Notification.id == notification_id).first()
    
    def get_user_notifications(self, user_id: int, skip: int = 0, limit: int = 100) -> List[Notification]:
        """获取用户通知"""
        return self.db.query(Notification).filter(Notification.user_id == user_id).offset(skip).limit(limit).all()
    
    def create_notification(self, user_id: int, notification_type: str, title: str, content: str,
                          send_email: bool = False, send_sms: bool = False, 
                          send_in_app: bool = True, is_important: bool = False) -> Optional[Notification]:
        """创建通知"""
        # 检查用户是否存在
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return None
        
        # 创建通知对象
        notification = Notification(
            user_id=user_id,
            notification_type=notification_type,
            title=title,
            content=content,
            send_email=send_email,
            send_sms=send_sms,
            send_in_app=send_in_app,
            is_important=is_important
        )
        
        # 添加到数据库
        self.db.add(notification)
        self.db.commit()
        self.db.refresh(notification)
        
        return notification
    
    def mark_as_read(self, notification_id: int) -> bool:
        """标记为已读"""
        notification = self.get_notification(notification_id)
        if not notification or notification.is_read:
            return False
        
        notification.is_read = True
        from datetime import datetime
        notification.read_at = datetime.utcnow()
        self.db.commit()
        
        return True
    
    def mark_all_as_read(self, user_id: int) -> int:
        """标记所有通知为已读"""
        from datetime import datetime
        updated_count = self.db.query(Notification).filter(
            Notification.user_id == user_id,
            Notification.is_read == False
        ).update({
            Notification.is_read: True,
            Notification.read_at: datetime.utcnow()
        })
        
        self.db.commit()
        return updated_count
    
    def delete_notification(self, notification_id: int) -> bool:
        """删除通知"""
        notification = self.get_notification(notification_id)
        if not notification:
            return False
        
        self.db.delete(notification)
        self.db.commit()
        
        return True
    
    def get_unread_count(self, user_id: int) -> int:
        """获取未读通知数量"""
        return self.db.query(Notification).filter(
            Notification.user_id == user_id,
            Notification.is_read == False
        ).count()

# 创建服务实例的工厂函数
def get_notification_service(db: Session):
    return NotificationService(db)