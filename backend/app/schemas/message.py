"""
消息相关的数据格式定义
"""

import uuid
from datetime import datetime

from pydantic import BaseModel


class MessageResponse(BaseModel):
    """单条消息的响应格式 — 前端渲染每个消息气泡用"""
    id: uuid.UUID
    sender_id: uuid.UUID                # 发送者 ID
    receiver_id: uuid.UUID | None = None  # 接收者 ID（私聊才有）
    room_id: uuid.UUID | None = None      # 群 ID（群聊才有）
    type: str                           # "text" / "image" / "emoji" / "voice"
    content: str                        # 消息内容（文字 or 文件 URL）
    status: str                         # "sent" / "failed"
    created_at: datetime                # 发送时间

    model_config = {"from_attributes": True}


class ConversationResponse(BaseModel):
    """会话列表里每一项的格式 — 前端聊天列表页用"""
    user_id: uuid.UUID          # 对方的用户 ID
    nickname: str               # 对方昵称
    avatar_url: str | None = None  # 对方头像
    last_message: str | None = None       # 最后一条消息内容
    last_message_at: datetime | None = None  # 最后消息时间
    status: str                 # 对方在线状态
