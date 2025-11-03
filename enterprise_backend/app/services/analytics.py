from sqlalchemy.orm import Session
from app.models.user import User
from app.models.transaction import Transaction
from app.models.admin import Admin
from datetime import datetime, timedelta
from typing import Dict, List, Any

class AnalyticsService:
    """分析服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_dashboard_stats(self) -> Dict[str, Any]:
        """获取仪表板统计数据"""
        # 用户统计
        total_users = self.db.query(User).count()
        active_users = self.db.query(User).filter(User.status == "ACTIVE").count()
        
        # 交易统计
        total_transactions = self.db.query(Transaction).count()
        completed_transactions = self.db.query(Transaction).filter(Transaction.status == "COMPLETED").count()
        
        # 管理员统计
        total_admins = self.db.query(Admin).count()
        
        return {
            "total_users": total_users,
            "active_users": active_users,
            "total_transactions": total_transactions,
            "completed_transactions": completed_transactions,
            "total_admins": total_admins
        }
    
    def get_user_growth_data(self, days: int = 30) -> List[Dict[str, Any]]:
        """获取用户增长数据"""
        # 计算起始日期
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # 按天统计用户增长
        growth_data = []
        for i in range(days):
            date = start_date + timedelta(days=i)
            next_date = date + timedelta(days=1)
            
            count = self.db.query(User).filter(
                User.created_at >= date,
                User.created_at < next_date
            ).count()
            
            growth_data.append({
                "date": date.strftime("%Y-%m-%d"),
                "count": count
            })
        
        return growth_data
    
    def get_transaction_stats(self) -> Dict[str, Any]:
        """获取交易统计"""
        # 交易类型统计
        transaction_types = {}
        for transaction_type in ["DEPOSIT", "WITHDRAWAL", "TRANSFER", "TRADE"]:
            count = self.db.query(Transaction).filter(
                Transaction.transaction_type == transaction_type
            ).count()
            transaction_types[transaction_type] = count
        
        # 交易状态统计
        transaction_statuses = {}
        for status in ["PENDING", "COMPLETED", "FAILED", "CANCELLED"]:
            count = self.db.query(Transaction).filter(
                Transaction.status == status
            ).count()
            transaction_statuses[status] = count
        
        return {
            "by_type": transaction_types,
            "by_status": transaction_statuses
        }
    
    def get_user_level_distribution(self) -> List[Dict[str, Any]]:
        """获取用户等级分布"""
        # 这里应该根据实际的用户等级表进行统计
        # 简化实现，假设只有5个等级
        distribution = []
        for level in range(6):  # 0-5级
            count = self.db.query(User).filter(User.vip_level == level).count()
            distribution.append({
                "level": level,
                "count": count,
                "name": f"Level {level}"
            })
        
        return distribution

# 创建服务实例的工厂函数
def get_analytics_service(db: Session):
    return AnalyticsService(db)