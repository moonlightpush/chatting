import uuid
from datetime import datetime

from pydantic import BaseModel


class FriendRequestSend(BaseModel):
    to_user_id: uuid.UUID


class FriendRequestResponse(BaseModel):
    id: uuid.UUID
    from_user_id: uuid.UUID
    to_user_id: uuid.UUID
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class FriendResponse(BaseModel):
    id: uuid.UUID
    nickname: str
    avatar_url: str | None = None
    signature: str | None = None
    status: str

    model_config = {"from_attributes": True}


class UserSearchResponse(BaseModel):
    id: uuid.UUID
    nickname: str
    avatar_url: str | None = None
    signature: str | None = None

    model_config = {"from_attributes": True}
