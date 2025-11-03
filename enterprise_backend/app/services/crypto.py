from sqlalchemy.orm import Session
from decimal import Decimal
from typing import Optional
from app.models.crypto import Token, Order, Wallet, OrderType, OrderStatus
from app.models.user import User
from app.utils.logger import logger

class CryptoService:
    """加密货币服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_order(
        self, 
        user_id: int, 
        token_id: int, 
        wallet_id: int, 
        order_type: OrderType, 
        amount: Decimal, 
        price: Decimal
    ) -> Optional[Order]:
        """
        创建交易订单
        
        Args:
            user_id: 用户ID
            token_id: 代币ID
            wallet_id: 钱包ID
            order_type: 订单类型
            amount: 数量
            price: 价格
            
        Returns:
            Order: 订单对象或None
        """
        try:
            # 验证用户、代币和钱包是否存在
            user = self.db.query(User).filter(User.id == user_id).first()
            token = self.db.query(Token).filter(Token.id == token_id).first()
            wallet = self.db.query(Wallet).filter(Wallet.id == wallet_id).first()
            
            if not user or not token or not wallet:
                logger.error("用户、代币或钱包未找到")
                return None
            
            # 检查钱包是否属于用户
            if wallet.user_id != user_id:
                logger.error("钱包不属于该用户")
                return None
            
            # 计算总价值和费用
            total_value = amount * price
            fee = total_value * Decimal('0.001')  # 0.1% 手续费
            
            # 创建订单
            order = Order(
                user_id=user_id,
                token_id=token_id,
                wallet_id=wallet_id,
                order_type=order_type,
                amount=amount,
                price=price,
                total_value=total_value,
                fee=fee,
                status=OrderStatus.PENDING
            )
            
            self.db.add(order)
            self.db.commit()
            self.db.refresh(order)
            
            logger.info(f"订单创建成功: order_id={order.id}")
            return order
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"创建订单失败: {str(e)}")
            return None
    
    def execute_order(self, order_id: int) -> bool:
        """
        执行订单
        
        Args:
            order_id: 订单ID
            
        Returns:
            bool: 是否执行成功
        """
        try:
            # 获取订单
            order = self.db.query(Order).filter(
                Order.id == order_id,
                Order.status == OrderStatus.PENDING
            ).first()
            
            if not order:
                logger.error(f"订单未找到或状态不正确: order_id={order_id}")
                return False
            
            # 这里应该实现实际的交易执行逻辑
            # 例如调用区块链API执行交易
            
            # 更新订单状态
            order.status = OrderStatus.COMPLETED
            order.completed_at = order.updated_at
            
            self.db.commit()
            logger.info(f"订单执行成功: order_id={order_id}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"执行订单失败: {str(e)}")
            return False
    
    def cancel_order(self, order_id: int) -> bool:
        """
        取消订单
        
        Args:
            order_id: 订单ID
            
        Returns:
            bool: 是否取消成功
        """
        try:
            # 获取订单
            order = self.db.query(Order).filter(
                Order.id == order_id,
                Order.status == OrderStatus.PENDING
            ).first()
            
            if not order:
                logger.error(f"订单未找到或状态不正确: order_id={order_id}")
                return False
            
            # 更新订单状态
            order.status = OrderStatus.CANCELLED
            
            self.db.commit()
            logger.info(f"订单取消成功: order_id={order_id}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"取消订单失败: {str(e)}")
            return False
    
    def get_user_orders(self, user_id: int, status: OrderStatus = None) -> list:
        """
        获取用户订单
        
        Args:
            user_id: 用户ID
            status: 订单状态（可选）
            
        Returns:
            list: 订单列表
        """
        query = self.db.query(Order).filter(Order.user_id == user_id)
        
        if status:
            query = query.filter(Order.status == status)
        
        return query.all()
    
    def update_token_price(self, token_id: int, price_usd: Decimal, price_btc: Decimal = None) -> bool:
        """
        更新代币价格
        
        Args:
            token_id: 代币ID
            price_usd: USD价格
            price_btc: BTC价格（可选）
            
        Returns:
            bool: 是否更新成功
        """
        try:
            token = self.db.query(Token).filter(Token.id == token_id).first()
            if not token:
                logger.error(f"代币未找到: token_id={token_id}")
                return False
            
            token.price_usd = price_usd
            if price_btc is not None:
                token.price_btc = price_btc
            
            self.db.commit()
            logger.info(f"代币价格更新成功: token_id={token_id}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"更新代币价格失败: {str(e)}")
            return False