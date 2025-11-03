from sqlalchemy.orm import Session
from ..models.user import User
from ..models.level import UserLevel
from datetime import datetime
from typing import Optional

class LevelService:
    """等级管理服务"""
    
    LEVEL_CRITERIA = {
        1: {"name": "Bronze", "min_volume": 0},
        2: {"name": "Silver", "min_volume": 10000},
        3: {"name": "Gold", "min_volume": 100000},
        4: {"name": "Platinum", "min_volume": 1000000},
        5: {"name": "Diamond", "min_volume": 10000000},
    }
    
    @staticmethod
    async def calculate_user_level(user_id: int, db: Session) -> int:
        """计算用户应该所属的等级"""
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            return None
        
        # 检查会员是否过期
        if (user.membership_expire_date and 
            user.membership_expire_date < datetime.utcnow()):
            user.vip_level = 0
            user.membership_start_date = None
            user.membership_expire_date = None
        
        # 根据交易量计算等级
        trading_volume = float(user.total_trading_volume) if user.total_trading_volume else 0
        
        new_level = 1
        for level in sorted(LevelService.LEVEL_CRITERIA.keys()):
            if trading_volume >= LevelService.LEVEL_CRITERIA[level]["min_volume"]:
                new_level = level
            else:
                break
        
        # 等级变化
        if new_level != user.user_level_id:
            old_level = user.user_level_id
            user.user_level_id = new_level
            db.commit()
            
            # 这里可以记录升级事件
            # await log_level_upgrade(user_id, old_level, new_level, db)
        
        return new_level
    
    @staticmethod
    async def get_level_benefits(level: int, db: Session) -> Optional[dict]:
        """获取等级福利"""
        level_info = db.query(UserLevel).filter(UserLevel.level == level).first()
        
        if not level_info:
            return None
        
        return {
            "name": level_info.name,
            "daily_withdrawal_limit": float(level_info.daily_withdrawal_limit) if level_info.daily_withdrawal_limit else 0,
            "daily_trading_limit": float(level_info.daily_trading_limit) if level_info.daily_trading_limit else 0,
            "transaction_fee_discount": float(level_info.transaction_fee_discount) if level_info.transaction_fee_discount else 1.0,
            "priority_support": level_info.priority_support,
            "exclusive_features": level_info.exclusive_features,
            "referral_bonus_rate": float(level_info.referral_bonus_rate) if level_info.referral_bonus_rate else 0,
        }
    
    @staticmethod
    async def upgrade_to_vip(user_id: int, vip_level: int, days: int, db: Session) -> dict:
        """升级为VIP（付费）"""
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise ValueError("用户不存在")
        
        if vip_level not in [1, 2, 3, 4, 5]:
            raise ValueError("VIP等级无效")
        
        # 计算费用（示例）
        vip_fees = {
            1: 9.99,    # 月 VIP
            2: 19.99,   # 高级 VIP
            3: 49.99,   # 白金 VIP
            4: 99.99,   # 钻石 VIP
            5: 199.99   # 皇冠 VIP
        }
        
        fee = vip_fees[vip_level] * days // 30
        
        # 扣费逻辑（需要支付系统集成）
        # ...
        
        user.vip_level = vip_level
        now = datetime.utcnow()
        user.membership_start_date = now
        user.membership_expire_date = now + timedelta(days=days)
        
        db.commit()
        
        return {
            "status": "success",
            "vip_level": vip_level,
            "expire_date": user.membership_expire_date,
            "fee": fee
        }