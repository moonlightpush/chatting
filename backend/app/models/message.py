"""
消息模型（messages 表）
- 存储所有聊天消息（私聊 + 群聊共用一张表）
- 私聊消息：sender_id + receiver_id 有值，room_id 为空
- 群聊消息：sender_id + room_id 有值，receiver_id 为空
- 类比前端 TypeScript：
  interface Message {
    id: string;
    sender_id: string;
    receiver_id?: string;    // 私聊才有
    room_id?: string;        // 群聊才有
    type: 'text' | 'image' | 'emoji' | 'voice';
    content: string;
    status: 'sent' | 'failed';
    created_at: Date;
  }
"""

import enum
import uuid

from sqlalchemy import ForeignKey, Enum, Text, Index
# ForeignKey = 外键约束（关联另一张表，类似前端的对象引用）
# Text = 不限长度的字符串类型（用于消息内容）
# Index = 数据库索引（加速查询，类似前端给列表加 key 优化渲染）

from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, UUIDMixin, TimestampMixin


class MessageType(str, enum.Enum):
    """消息类型枚举"""
    text = "text"       # 文字消息
    image = "image"     # 图片消息
    emoji = "emoji"     # 表情消息
    voice = "voice"     # 语音消息


class MessageStatus(str, enum.Enum):
    """消息发送状态"""
    sent = "sent"       # 已发送
    failed = "failed"   # 发送失败


class Message(Base, UUIDMixin, TimestampMixin):
    """
    消息表
    - __table_args__ 里定义了 3 个索引，用于加速常见查询：
      - 按发送者 + 时间查（查某人发的消息）
      - 按接收者 + 时间查（查某人收到的消息）
      - 按群聊 + 时间查（查群里的消息）
    - 类比前端：相当于给数组预先排好序，这样 .find() 更快
    """
    __tablename__ = "messages"
    __table_args__ = (
        Index("ix_messages_sender_created", "sender_id", "created_at"),
        Index("ix_messages_receiver_created", "receiver_id", "created_at"),
        Index("ix_messages_room_created", "room_id", "created_at"),
    )

    # ForeignKey("users.id") = 这个字段引用 users 表的 id 列
    # 类比前端：sender_id 的值一定是某个 User 的 id
    sender_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    receiver_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True  # 私聊才有，群聊为 null
    )
    room_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("rooms.id"), nullable=True  # 群聊才有，私聊为 null
    )
    type: Mapped[MessageType] = mapped_column(Enum(MessageType), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)  # 消息内容（文字/图片URL/语音URL）
    status: Mapped[MessageStatus] = mapped_column(
        Enum(MessageStatus), default=MessageStatus.sent
    )
