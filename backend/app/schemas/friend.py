"""
好友相关的数据格式定义
- API 请求/响应的数据结构
"""

import uuid
from datetime import datetime

from pydantic import BaseModel


class FriendRequestSend(BaseModel):
    """发送好友申请的请求体"""
    to_user_id: uuid.UUID  # 要添加的用户 ID


class FriendRequestResponse(BaseModel):
    """好友申请的响应格式（列表里每一项的结构）"""
    id: uuid.UUID              # 申请记录 ID
    from_user_id: uuid.UUID    # 谁发起的
    to_user_id: uuid.UUID      # 发给谁
    status: str                # "pending" / "accepted" / "rejected"
    created_at: datetime       # 申请时间

    model_config = {"from_attributes": True}


class FriendResponse(BaseModel):
    """好友列表里每一项的格式"""
    id: uuid.UUID
    nickname: str
    avatar_url: str | None = None
    signature: str | None = None
    status: str  # 在线状态

    model_config = {"from_attributes": True}


class UserSearchResponse(BaseModel):
    """搜索用户的响应格式"""
    id: uuid.UUID
    nickname: str
    avatar_url: str | None = None
    signature: str | None = None

    model_config = {"from_attributes": True}
