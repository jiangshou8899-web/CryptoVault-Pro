from fastapi import WebSocket
from typing import List, Dict, Any
import json
import asyncio
from app.utils.logger import logger

class ConnectionManager:
    """WebSocket连接管理器"""
    
    def __init__(self):
        # 存储活跃连接
        self.active_connections: List[WebSocket] = []
        # 存储用户连接映射
        self.user_connections: Dict[int, List[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, user_id: int = None):
        """连接WebSocket"""
        await websocket.accept()
        self.active_connections.append(websocket)
        
        if user_id:
            if user_id not in self.user_connections:
                self.user_connections[user_id] = []
            self.user_connections[user_id].append(websocket)
            
        logger.info(f"WebSocket连接建立: {websocket.client} (用户ID: {user_id})")
    
    def disconnect(self, websocket: WebSocket, user_id: int = None):
        """断开WebSocket连接"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            
        if user_id and user_id in self.user_connections:
            if websocket in self.user_connections[user_id]:
                self.user_connections[user_id].remove(websocket)
            if not self.user_connections[user_id]:  # 如果用户没有其他连接，删除键
                del self.user_connections[user_id]
                
        logger.info(f"WebSocket连接断开: {websocket.client} (用户ID: {user_id})")
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        """发送个人消息"""
        try:
            await websocket.send_text(message)
        except Exception as e:
            logger.error(f"发送个人消息失败: {e}")
            self.disconnect(websocket)
    
    async def send_personal_json(self, data: Dict[Any, Any], websocket: WebSocket):
        """发送个人JSON消息"""
        try:
            await websocket.send_text(json.dumps(data, ensure_ascii=False))
        except Exception as e:
            logger.error(f"发送个人JSON消息失败: {e}")
            self.disconnect(websocket)
    
    async def broadcast(self, message: str):
        """广播消息给所有连接"""
        for connection in self.active_connections.copy():
            try:
                await connection.send_text(message)
            except Exception as e:
                logger.error(f"广播消息失败: {e}")
                self.disconnect(connection)
    
    async def broadcast_json(self, data: Dict[Any, Any]):
        """广播JSON消息给所有连接"""
        for connection in self.active_connections.copy():
            try:
                await connection.send_text(json.dumps(data, ensure_ascii=False))
            except Exception as e:
                logger.error(f"广播JSON消息失败: {e}")
                self.disconnect(connection)
    
    async def send_to_user(self, user_id: int, message: str):
        """发送消息给特定用户的所有连接"""
        if user_id in self.user_connections:
            for connection in self.user_connections[user_id].copy():
                try:
                    await connection.send_text(message)
                except Exception as e:
                    logger.error(f"发送用户消息失败: {e}")
                    self.disconnect(connection, user_id)
    
    async def send_json_to_user(self, user_id: int, data: Dict[Any, Any]):
        """发送JSON消息给特定用户的所有连接"""
        if user_id in self.user_connections:
            for connection in self.user_connections[user_id].copy():
                try:
                    await connection.send_text(json.dumps(data, ensure_ascii=False))
                except Exception as e:
                    logger.error(f"发送用户JSON消息失败: {e}")
                    self.disconnect(connection, user_id)

# 创建全局连接管理器实例
manager = ConnectionManager()

class WebSocketNotifier:
    """WebSocket通知器"""
    
    @staticmethod
    async def notify_user_profile_update(user_id: int, profile_data: Dict[Any, Any]):
        """通知用户资料更新"""
        message = {
            "type": "profile_update",
            "data": profile_data,
            "timestamp": asyncio.get_event_loop().time()
        }
        await manager.send_json_to_user(user_id, message)
    
    @staticmethod
    async def notify_transaction_update(user_id: int, transaction_data: Dict[Any, Any]):
        """通知交易更新"""
        message = {
            "type": "transaction_update",
            "data": transaction_data,
            "timestamp": asyncio.get_event_loop().time()
        }
        await manager.send_json_to_user(user_id, message)
    
    @staticmethod
    async def notify_wallet_balance_update(user_id: int, wallet_data: Dict[Any, Any]):
        """通知钱包余额更新"""
        message = {
            "type": "wallet_update",
            "data": wallet_data,
            "timestamp": asyncio.get_event_loop().time()
        }
        await manager.send_json_to_user(user_id, message)
    
    @staticmethod
    async def notify_system_alert(alert_data: Dict[Any, Any]):
        """通知系统警报"""
        message = {
            "type": "system_alert",
            "data": alert_data,
            "timestamp": asyncio.get_event_loop().time()
        }
        await manager.broadcast_json(message)
    
    @staticmethod
    async def notify_user_notification(user_id: int, notification_data: Dict[Any, Any]):
        """通知用户新消息"""
        message = {
            "type": "user_notification",
            "data": notification_data,
            "timestamp": asyncio.get_event_loop().time()
        }
        await manager.send_json_to_user(user_id, message)