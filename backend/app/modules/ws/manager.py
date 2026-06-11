"""
WebSocket 连接管理器
- 管理所有在线用户的 WebSocket 连接
- 通过 Redis 维护在线状态
- 类比前端：相当于一个全局的 Map<userId, WebSocket>，知道谁在线、怎么给他发消息
"""

import json

from fastapi import WebSocket
from redis.asyncio import Redis
# Redis 的异步客户端
# 类比前端：一个超快的 key-value 存储，类似 Map 但跨进程共享

from app.config import settings


class ConnectionManager:
    """
    WebSocket 连接管理器（全局单例）
    - active_connections: 内存中的连接字典 {user_id: WebSocket对象}
    - redis: 用 Redis 存在线状态（这样多进程/多服务器部署时也能查到）
    """

    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}  # 当前进程内的连接
        self.redis: Redis | None = None

    async def connect(self, user_id: str, websocket: WebSocket):
        """
        用户连接 WebSocket 时调用
        1. 接受连接（握手）
        2. 存入内存字典
        3. 在 Redis 中标记为在线
        """
        await websocket.accept()                    # WebSocket 握手（类似前端的 ws.onopen）
        self.active_connections[user_id] = websocket
        if not self.redis:
            self.redis = Redis.from_url(settings.redis_url)  # 懒初始化 Redis 连接
        await self.redis.set(f"online:{user_id}", "online")  # Redis 中记录在线状态

    async def disconnect(self, user_id: str):
        """
        用户断开连接时调用
        - 从内存字典移除
        - 从 Redis 中删除在线标记
        """
        self.active_connections.pop(user_id, None)  # pop 不会报错即使 key 不存在
        if self.redis:
            await self.redis.delete(f"online:{user_id}")

    async def send_to_user(self, user_id: str, data: dict):
        """
        给指定用户发送消息
        - 从字典里找到对应的 WebSocket 连接，发送 JSON
        - 如果用户不在线（不在字典里），什么都不做
        - 类比前端：ws.send(JSON.stringify(data))
        """
        ws = self.active_connections.get(user_id)
        if ws:
            await ws.send_json(data)

    async def is_online(self, user_id: str) -> bool:
        """检查用户是否在线（优先查 Redis，fallback 到内存字典）"""
        if self.redis:
            return await self.redis.exists(f"online:{user_id}") > 0
        return user_id in self.active_connections

    async def set_status(self, user_id: str, status: str):
        """设置用户状态（online/busy/offline）"""
        if self.redis:
            await self.redis.set(f"online:{user_id}", status)


# 全局单例，整个应用共用一个管理器
manager = ConnectionManager()
