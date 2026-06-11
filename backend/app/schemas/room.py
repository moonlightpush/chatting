"""
群聊相关的数据格式定义
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class RoomCreateRequest(BaseModel):
    """创建群聊的请求体"""
    name: str = Field(min_length=1, max_length=50)           # 群名（1-50 字）
    description: str | None = Field(None, max_length=200)    # 群描述（可选，最长 200 字）


class RoomResponse(BaseModel):
    """群聊信息的响应格式"""
    id: uuid.UUID
    name: str
    description: str | None = None
    avatar_url: str | None = None
    owner_id: uuid.UUID      # 群主的 user_id
    created_at: datetime

    model_config = {"from_attributes": True}


class RoomMemberResponse(BaseModel):
    """群成员列表里每一项的格式"""
    user_id: uuid.UUID
    nickname: str
    avatar_url: str | None = None
    role: str               # "owner" / "admin" / "member"
    status: str             # 在线状态

    model_config = {"from_attributes": True}


class RoomUpdateRequest(BaseModel):
    """修改群信息的请求体"""
    name: str | None = Field(None, min_length=1, max_length=50)
    description: str | None = Field(None, max_length=200)
