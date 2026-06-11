"""
AI 机器人对话模型（bot_conversations 表）
- 存储用户和 AI 的对话历史，用于提供上下文记忆
- 每条记录是一轮对话中的一条消息（用户说的 or AI 回复的）
- 类比前端 TypeScript：
  interface BotConversation {
    id: string;
    user_id: string;
    role: 'user' | 'assistant';    // 谁说的
    content: string;               // 说了什么
    room_id?: string;              // 在哪个群触发的（可选）
    created_at: Date;
  }
"""

import enum
import uuid

from sqlalchemy import ForeignKey, Enum, Text, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, UUIDMixin, TimestampMixin


class BotRole(str, enum.Enum):
    """AI 对话角色"""
    user = "user"            # 用户说的话
    assistant = "assistant"  # AI 的回复


class BotConversation(Base, UUIDMixin, TimestampMixin):
    """
    AI 对话历史表
    - 按 user_id + created_at 建索引，方便快速查询某人的最近 N 轮对话
    - room_id 可选：如果是群聊里 @AI助手 触发的，会记录群 ID
    """
    __tablename__ = "bot_conversations"
    __table_args__ = (
        Index("ix_bot_conversations_user_created", "user_id", "created_at"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False   # 哪个用户的对话
    )
    role: Mapped[BotRole] = mapped_column(Enum(BotRole), nullable=False)  # user 还是 assistant
    content: Mapped[str] = mapped_column(Text, nullable=False)       # 消息内容
    room_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("rooms.id"), nullable=True    # 可选：群聊触发时记录群 ID
    )
