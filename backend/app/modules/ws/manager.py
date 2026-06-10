import json
from fastapi import WebSocket
from redis.asyncio import Redis

from app.config import settings


class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}
        self.redis: Redis | None = None

    async def connect(self, user_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[user_id] = websocket
        if not self.redis:
            self.redis = Redis.from_url(settings.redis_url)
        await self.redis.set(f"online:{user_id}", "online")

    async def disconnect(self, user_id: str):
        self.active_connections.pop(user_id, None)
        if self.redis:
            await self.redis.delete(f"online:{user_id}")

    async def send_to_user(self, user_id: str, data: dict):
        ws = self.active_connections.get(user_id)
        if ws:
            await ws.send_json(data)

    async def is_online(self, user_id: str) -> bool:
        if self.redis:
            return await self.redis.exists(f"online:{user_id}") > 0
        return user_id in self.active_connections

    async def set_status(self, user_id: str, status: str):
        if self.redis:
            await self.redis.set(f"online:{user_id}", status)


manager = ConnectionManager()
