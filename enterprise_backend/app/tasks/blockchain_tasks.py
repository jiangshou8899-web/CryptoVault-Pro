import asyncio
import logging
from sqlalchemy.orm import Session
from typing import Dict, List
from app.database import get_db
from app.services.crypto import CryptoService
from app.services.blockchain import BlockchainService
from app.services.withdrawal import WithdrawalService
from app.services.deposit import DepositService
from app.models.crypto import Order, OrderStatus
from app.models.blockchain import Transaction, TransactionStatus
from app.utils.logger import logger

class BlockchainTaskManager:
    """区块链任务管理器"""
    
    def __init__(self):
        self.running = False
        self.blockchain_service = BlockchainService()
        self.tasks = []
    
    async def start(self):
        """启动所有后台任务"""
        self.running = True
        logger.info("启动区块链任务管理器")
        
        # 创建任务
        self.tasks = [
            asyncio.create_task(self._process_pending_orders()),
            asyncio.create_task(self._process_withdrawals()),
            asyncio.create_task(self._process_deposits()),
            asyncio.create_task(self._sync_token_prices())
        ]
        
        # 等待所有任务完成
        await asyncio.gather(*self.tasks, return_exceptions=True)
    
    async def stop(self):
        """停止所有后台任务"""
        self.running = False
        logger.info("停止区块链任务管理器")
        
        # 取消所有任务
        for task in self.tasks:
            if not task.done():
                task.cancel()
        
        # 等待任务完成
        await asyncio.gather(*self.tasks, return_exceptions=True)
    
    async def _process_pending_orders(self):
        """处理待执行订单"""
        while self.running:
            try:
                # 获取数据库会话
                db_gen = get_db()
                db: Session = next(db_gen)
                
                crypto_service = CryptoService(db)
                
                # 获取待处理订单
                pending_orders = db.query(Order).filter(
                    Order.status == OrderStatus.PENDING
                ).all()
                
                for order in pending_orders:
                    # 执行订单
                    success = crypto_service.execute_order(order.id)
                    if success:
                        logger.info(f"订单执行成功: order_id={order.id}")
                    else:
                        logger.error(f"订单执行失败: order_id={order.id}")
                
                # 关闭数据库会话
                db.close()
                
                # 等待一段时间后继续
                await asyncio.sleep(60)  # 每分钟检查一次
                
            except Exception as e:
                logger.error(f"处理待执行订单时出错: {str(e)}")
                await asyncio.sleep(5)
    
    async def _process_withdrawals(self):
        """处理提现请求"""
        while self.running:
            try:
                # 获取数据库会话
                db_gen = get_db()
                db: Session = next(db_gen)
                
                withdrawal_service = WithdrawalService(db)
                
                # 获取待处理的提现请求
                pending_withdrawals = withdrawal_service.get_pending_withdrawals()
                
                for withdrawal in pending_withdrawals:
                    # 处理提现
                    success = withdrawal_service.process_withdrawal(withdrawal.id)
                    if success:
                        logger.info(f"提现处理成功: transaction_id={withdrawal.id}")
                    else:
                        logger.error(f"提现处理失败: transaction_id={withdrawal.id}")
                
                # 关闭数据库会话
                db.close()
                
                # 等待一段时间后继续
                await asyncio.sleep(30)  # 每30秒检查一次
                
            except Exception as e:
                logger.error(f"处理提现请求时出错: {str(e)}")
                await asyncio.sleep(5)
    
    async def _process_deposits(self):
        """处理存款请求"""
        while self.running:
            try:
                # 获取数据库会话
                db_gen = get_db()
                db: Session = next(db_gen)
                
                deposit_service = DepositService(db)
                
                # 获取待处理的存款
                pending_deposits = deposit_service.get_pending_deposits()
                
                for deposit in pending_deposits:
                    # 验证区块链交易
                    tx_details = deposit_service.validate_transaction(
                        deposit.tx_hash, 
                        deposit.blockchain
                    )
                    
                    if tx_details and tx_details.get("success"):
                        # 处理存款
                        success = deposit_service.process_deposit(
                            tx_hash=deposit.tx_hash,
                            from_address=tx_details['from_address'],
                            to_address=tx_details['to_address'],
                            amount=tx_details['amount'],
                            blockchain=deposit.blockchain,
                            fee=tx_details['fee']
                        )
                        
                        if success:
                            logger.info(f"存款处理成功: tx_hash={deposit.tx_hash}")
                        else:
                            logger.error(f"存款处理失败: tx_hash={deposit.tx_hash}")
                
                # 关闭数据库会话
                db.close()
                
                # 等待一段时间后继续
                await asyncio.sleep(30)  # 每30秒检查一次
                
            except Exception as e:
                logger.error(f"处理存款请求时出错: {str(e)}")
                await asyncio.sleep(5)
    
    async def _sync_token_prices(self):
        """同步代币价格"""
        while self.running:
            try:
                # 获取数据库会话
                db_gen = get_db()
                db: Session = next(db_gen)
                
                # 这里应该实现实际的价格同步逻辑
                # 例如从交易所API获取价格并更新数据库
                
                logger.info("同步代币价格...")
                
                # 关闭数据库会话
                db.close()
                
                # 等待一段时间后继续
                await asyncio.sleep(300)  # 每5分钟同步一次
                
            except Exception as e:
                logger.error(f"同步代币价格时出错: {str(e)}")
                await asyncio.sleep(5)

# 全局任务管理器实例
task_manager = BlockchainTaskManager()