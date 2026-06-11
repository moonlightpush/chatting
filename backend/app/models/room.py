"""
群聊模型（rooms 表 + room_members 表）
- Room = 群聊信息（群名、描述、群主）
- RoomMember = 群成员关系（谁在哪个群，角色是什么）
- 类比前端 TypeScript：
  interface Room {
    id: string;
    name: string;
    description?: string;
    avatar_url?: string;
    owner_id: string;
    created_at: Date;
  }
  interface RoomMember {
    id: string;
    room_id: string;
    user_id: string;
    role: 'owner' | 'admin' | 'member';
    created_at: Date;
  }
"""

import enum
import uuid

from sqlalchemy import ForeignKey, String, Enum, UniqueConstraint
# UniqueConstraint = 联合唯一约束（确保同一个人不能重复加入同一个群）

from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, UUIDMixin, TimestampMixin


class Room(Base, UUIDMixin, TimestampMixin):
    """群聊表"""
    __tablename__ = "rooms"

    name: Mapped[str] = mapped_column(String(50), nullable=False)          # 群名（最长 50 字）
    description: Mapped[str | None] = mapped_column(String(200), nullable=True)  # 群描述（可选）
    avatar_url: Mapped[str | None] = mapped_column(String, nullable=True)  # 群头像（可选）
    owner_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False         # 群主的 user_id
    )


class RoomRole(str, enum.Enum):
    """群成员角色枚举"""
    owner = "owner"      # 群主（最高权限，可以做一切操作）
    admin = "admin"      # 管理员（可以踢普通成员、改群信息）
    member = "member"    # 普通成员（只能聊天）


class RoomMember(Base, UUIDMixin, TimestampMixin):
    """
    群成员表
    - UniqueConstraint 确保一个用户在一个群里只有一条记录
    - 类比前端：相当于 Set，不会有重复的 (room_id, user_id) 组合
    """
    __tablename__ = "room_members"
    __table_args__ = (
        UniqueConstraint("room_id", "user_id", name="uq_room_member"),
    )

    room_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("rooms.id"), nullable=False   # 属于哪个群
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False   # 哪个用户
    )
    role: Mapped[RoomRole] = mapped_column(
        Enum(RoomRole), default=RoomRole.member                      # 角色，默认普通成员
    )
