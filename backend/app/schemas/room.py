import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class RoomCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    description: str | None = Field(None, max_length=200)


class RoomResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None = None
    avatar_url: str | None = None
    owner_id: uuid.UUID
    created_at: datetime

    model_config = {"from_attributes": True}


class RoomMemberResponse(BaseModel):
    user_id: uuid.UUID
    nickname: str
    avatar_url: str | None = None
    role: str
    status: str

    model_config = {"from_attributes": True}


class RoomUpdateRequest(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=50)
    description: str | None = Field(None, max_length=200)
