import uuid
from datetime import datetime

from pydantic import BaseModel


class MessageResponse(BaseModel):
    id: uuid.UUID
    sender_id: uuid.UUID
    receiver_id: uuid.UUID | None = None
    room_id: uuid.UUID | None = None
    type: str
    content: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ConversationResponse(BaseModel):
    user_id: uuid.UUID
    nickname: str
    avatar_url: str | None = None
    last_message: str | None = None
    last_message_at: datetime | None = None
    status: str
