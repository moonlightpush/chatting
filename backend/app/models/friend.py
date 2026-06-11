"""
好友关系模型（friendships 表 + friend_requests 表）
- Friendship = 已确认的好友关系（双向：A→B 和 B→A 各一条记录）
- FriendRequest = 好友申请（pending/accepted/rejected）
- 类比前端 TypeScript：
  interface Friendship {
    id: string;
    user_id: string;      // 我
    friend_id: string;    // 我的好友
    created_at: Date;
  }
  interface FriendRequest {
    id: string;
    from_user_id: string;  // 谁发起的
    to_user_id: string;    // 发给谁
    status: 'pending' | 'accepted' | 'rejected';
    created_at: Date;
  }
"""

import enum
import uuid

from sqlalchemy import ForeignKey, Enum, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, UUIDMixin, TimestampMixin


class Friendship(Base, UUIDMixin, TimestampMixin):
    """
    好友关系表（双向存储）
    - 如果 A 和 B 是好友，会有两条记录：A→B 和 B→A
    - 这样查"我的好友列表"只需要 WHERE user_id = 我
    - UniqueConstraint 确保同一对好友关系不会重复
    """
    __tablename__ = "friendships"
    __table_args__ = (
        UniqueConstraint("user_id", "friend_id", name="uq_friendship"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    friend_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )


class FriendRequestStatus(str, enum.Enum):
    """好友申请状态"""
    pending = "pending"      # 等待处理
    accepted = "accepted"    # 已接受
    rejected = "rejected"    # 已拒绝


class FriendRequest(Base, UUIDMixin, TimestampMixin):
    """好友申请表"""
    __tablename__ = "friend_requests"

    from_user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False   # 发起申请的人
    )
    to_user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False   # 接收申请的人
    )
    status: Mapped[FriendRequestStatus] = mapped_column(
        Enum(FriendRequestStatus), default=FriendRequestStatus.pending  # 默认为待处理
    )
