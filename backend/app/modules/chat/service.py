"""
聊天服务层（业务逻辑）
- 获取会话列表、获取聊天记录
- 类比前端：相当于 services/chat.ts
"""

import uuid

from sqlalchemy import select, or_, and_, desc
# desc = 降序排列（最新的在前，类似 .sort((a,b) => b.time - a.time)）

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.message import Message
from app.models.user import User


async def get_conversations(db: AsyncSession, user_id: str) -> list[dict]:
    """
    获取会话列表（只针对私聊）
    工作流程：
    1. 查出我发过消息和收到消息的所有"对方"的 ID（去重）
    2. 对每个对方，查出最后一条消息
    3. 按最后消息时间倒序排列

    类比前端：
    - 类似微信的聊天列表，每个 item 显示对方头像、昵称、最后一条消息
    - conversations.sort((a,b) => b.lastMsg.time - a.lastMsg.time)
    """
    uid = uuid.UUID(user_id)

    # 找出所有和我私聊过的人的 ID
    # sent = 我发送的私聊消息里的 receiver_id
    sent = select(Message.receiver_id.label("other_id")).where(
        and_(Message.sender_id == uid, Message.receiver_id.isnot(None), Message.room_id.is_(None))
    )
    # received = 我收到的私聊消息里的 sender_id
    received = select(Message.sender_id.label("other_id")).where(
        and_(Message.receiver_id == uid, Message.room_id.is_(None))
    )
    # union = 合并去重（得到所有和我聊过天的人）
    union = sent.union(received).subquery()

    result = await db.execute(select(union.c.other_id))
    other_ids = [row[0] for row in result.all()]

    conversations = []
    for other_id in other_ids:
        # 获取对方的用户信息
        user_result = await db.execute(select(User).where(User.id == other_id))
        user = user_result.scalar_one_or_none()
        if not user:
            continue

        # 获取和对方的最后一条消息
        last_msg_result = await db.execute(
            select(Message)
            .where(
                or_(
                    and_(Message.sender_id == uid, Message.receiver_id == other_id),
                    and_(Message.sender_id == other_id, Message.receiver_id == uid),
                )
            )
            .order_by(desc(Message.created_at))
            .limit(1)
        )
        last_msg = last_msg_result.scalar_one_or_none()

        conversations.append({
            "user_id": other_id,
            "nickname": user.nickname,
            "avatar_url": user.avatar_url,
            "last_message": last_msg.content if last_msg else None,
            "last_message_at": last_msg.created_at if last_msg else None,
            "status": user.status.value if user.status else "offline",
        })

    # 按最后消息时间降序排列（最近聊的排在最前面）
    conversations.sort(key=lambda x: x["last_message_at"] or "", reverse=True)
    return conversations


async def get_messages(db: AsyncSession, user_id: str, other_user_id: str, limit: int = 50, offset: int = 0) -> list[Message]:
    """
    获取两人之间的私聊记录
    - 查双向消息：我发给 TA 的 + TA 发给我的
    - 按时间倒序（最新消息在前），支持分页（limit/offset）
    - 类比前端：chatHistory.filter(msg => 是我们俩之间的).slice(offset, offset+limit)
    """
    uid = uuid.UUID(user_id)
    other_uid = uuid.UUID(other_user_id)

    result = await db.execute(
        select(Message)
        .where(
            and_(
                Message.room_id.is_(None),  # 只查私聊消息（排除群聊）
                or_(
                    and_(Message.sender_id == uid, Message.receiver_id == other_uid),   # 我发给 TA
                    and_(Message.sender_id == other_uid, Message.receiver_id == uid),   # TA 发给我
                ),
            )
        )
        .order_by(desc(Message.created_at))
        .offset(offset)
        .limit(limit)
    )
    return list(result.scalars().all())
