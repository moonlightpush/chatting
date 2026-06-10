import uuid

from sqlalchemy import select, or_, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.message import Message
from app.models.user import User


async def get_conversations(db: AsyncSession, user_id: str) -> list[dict]:
    uid = uuid.UUID(user_id)

    # Get distinct users we've chatted with (private messages only)
    sent = select(Message.receiver_id.label("other_id")).where(
        and_(Message.sender_id == uid, Message.receiver_id.isnot(None), Message.room_id.is_(None))
    )
    received = select(Message.sender_id.label("other_id")).where(
        and_(Message.receiver_id == uid, Message.room_id.is_(None))
    )
    union = sent.union(received).subquery()

    result = await db.execute(select(union.c.other_id))
    other_ids = [row[0] for row in result.all()]

    conversations = []
    for other_id in other_ids:
        # Get user info
        user_result = await db.execute(select(User).where(User.id == other_id))
        user = user_result.scalar_one_or_none()
        if not user:
            continue

        # Get last message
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

    conversations.sort(key=lambda x: x["last_message_at"] or "", reverse=True)
    return conversations


async def get_messages(db: AsyncSession, user_id: str, other_user_id: str, limit: int = 50, offset: int = 0) -> list[Message]:
    uid = uuid.UUID(user_id)
    other_uid = uuid.UUID(other_user_id)

    result = await db.execute(
        select(Message)
        .where(
            and_(
                Message.room_id.is_(None),
                or_(
                    and_(Message.sender_id == uid, Message.receiver_id == other_uid),
                    and_(Message.sender_id == other_uid, Message.receiver_id == uid),
                ),
            )
        )
        .order_by(desc(Message.created_at))
        .offset(offset)
        .limit(limit)
    )
    return list(result.scalars().all())
