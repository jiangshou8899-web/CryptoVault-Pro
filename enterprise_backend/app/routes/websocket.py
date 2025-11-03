from fastapi import APIRouter, WebSocket, Depends, HTTPException, status
from sqlalchemy.orm import Session
import json
from typing import Dict, List
from app.database import get_db
from app.models.user import User
from app.core.dependencies import get_current_user_ws
from app.utils.logger import logger

router = APIRouter(prefix="/ws", tags=["WebSocket"])

# 存储活跃的WebSocket连接
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[int, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: int):
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)
        logger.info(f"用户 {user_id} 已连接到WebSocket")

    def disconnect(self, websocket: WebSocket, user_id: int):
        if user_id in self.active_connections:
            self.active_connections[user_id].remove(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
        logger.info(f"用户 {user_id} 已断开WebSocket连接")

    async def send_personal_message(self, message: str, user_id: int):
        if user_id in self.active_connections:
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_text(message)
                except Exception as e:
                    logger.error(f"发送个人消息失败: {str(e)}")

    async def broadcast(self, message: str):
        for user_id in self.active_connections:
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_text(message)
                except Exception as e:
                    logger.error(f"广播消息失败: {str(e)}")

# 创建全局连接管理器
manager = ConnectionManager()

@router.websocket("/notifications")
async def websocket_notifications(websocket: WebSocket, db: Session = Depends(get_db)):
    """通知WebSocket端点"""
    try:
        # 验证用户身份（简化验证）
        # 在实际应用中，应该通过token验证用户身份
        user_id = websocket.query_params.get("user_id")
        if not user_id:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
        
        user_id = int(user_id)
        
        # 连接用户
        await manager.connect(websocket, user_id)
        
        try:
            while True:
                # 接收消息（这里主要用于保持连接）
                data = await websocket.receive_text()
                # 可以处理客户端发送的消息
                await websocket.send_text(f"收到消息: {data}")
        except Exception as e:
            logger.error(f"WebSocket通信错误: {str(e)}")
        finally:
            manager.disconnect(websocket, user_id)
    except Exception as e:
        logger.error(f"WebSocket连接错误: {str(e)}")
        await websocket.close(code=status.WS_1011_INTERNAL_ERROR)

@router.websocket("/market-data")
async def websocket_market_data(websocket: WebSocket):
    """市场数据WebSocket端点"""
    await websocket.accept()
    try:
        while True:
            # 这里应该发送实时市场数据
            # 为简化示例，我们发送一个模拟消息
            await websocket.send_text(json.dumps({
                "type": "market_update",
                "timestamp": "2023-01-01T00:00:00Z",
                "data": {
                    "prices": {
                        "BTC": 20000.00,
                        "ETH": 1500.00
                    }
                }
            }))
            # 每30秒发送一次更新
            import asyncio
            await asyncio.sleep(30)
    except Exception as e:
        logger.error(f"市场数据WebSocket错误: {str(e)}")
    finally:
        await websocket.close()

# 通知服务函数
async def notify_user(user_id: int, notification_data: dict):
    """向特定用户发送通知"""
    message = json.dumps({
        "type": "notification",
        "data": notification_data
    })
    await manager.send_personal_message(message, user_id)

async def broadcast_market_data(data: dict):
    """广播市场数据"""
    message = json.dumps({
        "type": "market_data",
        "data": data
    })
    await manager.broadcast(message)