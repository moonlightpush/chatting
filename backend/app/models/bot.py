import enum
import uuid

from sqlalchemy import ForeignKey, Enum, Text, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, UUIDMixin, TimestampMixin


class BotRole(str, enum.Enum):
    user = "user"
    assistant = "assistant"


class BotConversation(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "bot_conversations"
    __table_args__ = (
        Index("ix_bot_conversations_user_created", "user_id", "created_at"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    role: Mapped[BotRole] = mapped_column(Enum(BotRole), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    room_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("rooms.id"), nullable=True
    )
