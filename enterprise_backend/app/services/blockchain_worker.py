import asyncio
import time
from sqlalchemy.orm import Session
from decimal import Decimal
from typing import List
from app.database import get_db
from app.services.deposit import DepositService
from app.services.withdrawal import WithdrawalService
from app.services.blockchain import BlockchainService
from app.models.blockchain import Transaction, TransactionType, TransactionStatus
from app.utils.logger import logger

class BlockchainWorker:
    """区块链工作线程"""
    
    def __init__(self):
        self.blockchain_service = BlockchainService()
        self.running = False
    
    def add_blockchain(self, blockchain: str, rpc_url: str):
        """
        添加区块链RPC端点
        
        Args:
            blockchain: 区块链名称
            rpc_url: RPC URL
        """
        self.blockchain_service.add_rpc_endpoint(blockchain, rpc_url)
    
    async def start(self):
        """启动工作线程"""
        self.running = True
        logger.info("启动区块链工作线程")
        
        # 创建多个任务来处理不同的功能
        tasks = [
            self._process_deposits(),
            self._process_withdrawals(),
            self._confirm_transactions(),
            self._listen_for_events()
        ]
        
        await asyncio.gather(*tasks)
    
    async def stop(self):
        """停止工作线程"""
        self.running = False
        logger.info("停止区块链工作线程")
    
    async def _process_deposits(self):
        """处理存款"""
        while self.running:
            try:
                # 获取数据库会话
                db_gen = get_db()
                db: Session = next(db_gen)
                
                deposit_service = DepositService(db)
                pending_deposits = deposit_service.get_pending_deposits()
                
                for deposit in pending_deposits:
                    # 验证交易
                    tx_details = deposit_service.validate_transaction(
                        deposit.tx_hash, 
                        deposit.blockchain
                    )
                    
                    if tx_details:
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
                            logger.info(f"存款处理成功: {deposit.tx_hash}")
                        else:
                            logger.error(f"存款处理失败: {deposit.tx_hash}")
                
                # 关闭数据库会话
                db.close()
                
                # 等待一段时间后继续
                await asyncio.sleep(30)  # 每30秒检查一次
                
            except Exception as e:
                logger.error(f"处理存款时出错: {str(e)}")
                await asyncio.sleep(5)
    
    async def _process_withdrawals(self):
        """处理提现"""
        while self.running:
            try:
                # 获取数据库会话
                db_gen = get_db()
                db: Session = next(db_gen)
                
                withdrawal_service = WithdrawalService(db)
                pending_withdrawals = withdrawal_service.get_pending_withdrawals()
                
                for withdrawal in pending_withdrawals:
                    # 处理提现
                    success = withdrawal_service.process_withdrawal(withdrawal.id)
                    
                    if success:
                        logger.info(f"提现处理成功: {withdrawal.id}")
                    else:
                        logger.error(f"提现处理失败: {withdrawal.id}")
                
                # 关闭数据库会话
                db.close()
                
                # 等待一段时间后继续
                await asyncio.sleep(30)  # 每30秒检查一次
                
            except Exception as e:
                logger.error(f"处理提现时出错: {str(e)}")
                await asyncio.sleep(5)
    
    async def _confirm_transactions(self):
        """确认交易"""
        while self.running:
            try:
                # 获取数据库会话
                db_gen = get_db()
                db: Session = next(db_gen)
                
                withdrawal_service = WithdrawalService(db)
                unconfirmed_withdrawals = withdrawal_service.get_unconfirmed_withdrawals()
                
                for withdrawal in unconfirmed_withdrawals:
                    if withdrawal.tx_hash:
                        # 确认交易
                        success = withdrawal_service.confirm_withdrawal(withdrawal.tx_hash)
                        
                        if success:
                            logger.info(f"交易确认成功: {withdrawal.tx_hash}")
                        else:
                            logger.error(f"交易确认失败: {withdrawal.tx_hash}")
                
                # 关闭数据库会话
                db.close()
                
                # 等待一段时间后继续
                await asyncio.sleep(60)  # 每60秒检查一次
                
            except Exception as e:
                logger.error(f"确认交易时出错: {str(e)}")
                await asyncio.sleep(5)
    
    async def _listen_for_events(self):
        """监听区块链事件"""
        while self.running:
            try:
                # 这里应该实现实际的事件监听逻辑
                # 为简化示例，我们只记录日志
                logger.info("监听区块链事件中...")
                
                # 等待一段时间后继续
                await asyncio.sleep(120)  # 每120秒检查一次
                
            except Exception as e:
                logger.error(f"监听事件时出错: {str(e)}")
                await asyncio.sleep(5)

# 全局工作线程实例
worker = BlockchainWorker()