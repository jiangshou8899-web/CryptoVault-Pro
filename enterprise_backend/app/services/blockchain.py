from typing import Optional, Dict, Any, List
from decimal import Decimal
from web3 import Web3
from web3.exceptions import TransactionNotFound
import json
import asyncio
from app.utils.logger import logger

class BlockchainService:
    """区块链服务"""
    
    def __init__(self):
        self.rpc_endpoints = {}  # 存储不同链的RPC端点
        self.web3_instances = {}  # 存储Web3实例
    
    def add_rpc_endpoint(self, blockchain: str, rpc_url: str):
        """
        添加RPC端点
        
        Args:
            blockchain: 区块链名称
            rpc_url: RPC URL
        """
        self.rpc_endpoints[blockchain] = rpc_url
        # 创建Web3实例
        self.web3_instances[blockchain] = Web3(Web3.HTTPProvider(rpc_url))
        logger.info(f"添加RPC端点: {blockchain} -> {rpc_url}")
    
    def get_web3_instance(self, blockchain: str) -> Optional[Web3]:
        """
        获取Web3实例
        
        Args:
            blockchain: 区块链名称
            
        Returns:
            Web3: Web3实例或None
        """
        return self.web3_instances.get(blockchain)
    
    def verify_transaction(self, tx_hash: str, blockchain: str) -> Optional[Dict]:
        """
        验证区块链交易
        
        Args:
            tx_hash: 交易哈希
            blockchain: 区块链名称
            
        Returns:
            Dict: 交易详情或None
        """
        try:
            web3 = self.get_web3_instance(blockchain)
            if not web3:
                logger.error(f"未找到区块链 {blockchain} 的Web3实例")
                return None
            
            # 获取交易详情
            transaction = web3.eth.get_transaction(tx_hash)
            if not transaction:
                logger.warning(f"未找到交易: {tx_hash}")
                return None
            
            # 获取交易收据
            receipt = web3.eth.get_transaction_receipt(tx_hash)
            
            # 获取区块信息
            block = web3.eth.get_block(transaction['blockNumber'])
            
            return {
                'tx_hash': tx_hash,
                'from_address': transaction['from'],
                'to_address': transaction['to'],
                'amount': web3.from_wei(transaction['value'], 'ether'),
                'gas_price': web3.from_wei(transaction['gasPrice'], 'gwei'),
                'gas_used': receipt['gasUsed'] if receipt else None,
                'block_number': transaction['blockNumber'],
                'block_timestamp': block['timestamp'],
                'confirmations': self._get_confirmations(web3, transaction['blockNumber']),
                'status': receipt['status'] if receipt else None,
                'success': receipt['status'] == 1 if receipt else False
            }
            
        except TransactionNotFound:
            logger.warning(f"交易未找到: {tx_hash}")
            return None
        except Exception as e:
            logger.error(f"验证交易失败: {str(e)}")
            return None
    
    def _get_confirmations(self, web3: Web3, block_number: int) -> int:
        """
        获取交易确认数
        
        Args:
            web3: Web3实例
            block_number: 区块号
            
        Returns:
            int: 确认数
        """
        try:
            latest_block = web3.eth.block_number
            return latest_block - block_number + 1
        except Exception as e:
            logger.error(f"获取确认数失败: {str(e)}")
            return 0
    
    def get_balance(self, address: str, blockchain: str) -> Optional[Decimal]:
        """
        获取地址余额
        
        Args:
            address: 地址
            blockchain: 区块链名称
            
        Returns:
            Decimal: 余额或None
        """
        try:
            web3 = self.get_web3_instance(blockchain)
            if not web3:
                logger.error(f"未找到区块链 {blockchain} 的Web3实例")
                return None
            
            balance_wei = web3.eth.get_balance(address)
            balance_eth = web3.from_wei(balance_wei, 'ether')
            return Decimal(str(balance_eth))
            
        except Exception as e:
            logger.error(f"获取余额失败: {str(e)}")
            return None
    
    def send_transaction(self, from_address: str, to_address: str, amount: Decimal, 
                        private_key: str, blockchain: str) -> Optional[Dict]:
        """
        发送交易
        
        Args:
            from_address: 发送方地址
            to_address: 接收方地址
            amount: 金额
            private_key: 私钥
            blockchain: 区块链名称
            
        Returns:
            Dict: 交易结果或None
        """
        try:
            web3 = self.get_web3_instance(blockchain)
            if not web3:
                logger.error(f"未找到区块链 {blockchain} 的Web3实例")
                return None
            
            # 构建交易
            nonce = web3.eth.get_transaction_count(from_address)
            gas_price = web3.eth.gas_price
            amount_wei = web3.to_wei(float(amount), 'ether')
            
            transaction = {
                'to': to_address,
                'value': amount_wei,
                'gas': 21000,
                'gasPrice': gas_price,
                'nonce': nonce,
            }
            
            # 签名交易
            signed_txn = web3.eth.account.sign_transaction(transaction, private_key)
            
            # 发送交易
            tx_hash = web3.eth.send_raw_transaction(signed_txn.rawTransaction)
            tx_hash_hex = web3.to_hex(tx_hash)
            
            logger.info(f"交易已发送: {tx_hash_hex}")
            return {
                'success': True,
                'tx_hash': tx_hash_hex,
                'blockchain': blockchain
            }
            
        except Exception as e:
            logger.error(f"发送交易失败: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'blockchain': blockchain
            }
    
    async def listen_for_events(self, blockchain: str, contract_address: str, 
                               event_name: str, callback):
        """
        监听合约事件
        
        Args:
            blockchain: 区块链名称
            contract_address: 合约地址
            event_name: 事件名称
            callback: 回调函数
        """
        web3 = self.get_web3_instance(blockchain)
        if not web3:
            logger.error(f"未找到区块链 {blockchain} 的Web3实例")
            return
        
        # 这里应该实现实际的事件监听逻辑
        # 为简化示例，我们只记录日志
        logger.info(f"开始监听事件: {blockchain} -> {contract_address} -> {event_name}")
        
        # 模拟事件监听
        while True:
            await asyncio.sleep(10)  # 每10秒检查一次
            # 在实际实现中，这里应该检查新区块并处理事件
    
    def get_latest_block(self, blockchain: str) -> Optional[Dict]:
        """
        获取最新区块信息
        
        Args:
            blockchain: 区块链名称
            
        Returns:
            Dict: 区块信息或None
        """
        try:
            web3 = self.get_web3_instance(blockchain)
            if not web3:
                logger.error(f"未找到区块链 {blockchain} 的Web3实例")
                return None
            
            block = web3.eth.get_block('latest')
            return {
                'block_number': block['number'],
                'timestamp': block['timestamp'],
                'transactions_count': len(block['transactions']),
                'gas_used': block['gasUsed'],
                'gas_limit': block['gasLimit']
            }
            
        except Exception as e:
            logger.error(f"获取最新区块失败: {str(e)}")
            return None