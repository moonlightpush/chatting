import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc, or_, and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user_id
from app.models.message import Message, MessageType
from app.schemas.message import MessageResponse, ConversationResponse
from app.modules.chat.service import get_conversations, get_messages

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.get("/conversations", response_model=list[ConversationResponse])
async def list_conversations(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    return await get_conversations(db, user_id)


@router.get("/search")
async def search_messages(
    q: str = Query(min_length=1),
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    uid = uuid.UUID(user_id)
    stmt = (
        select(Message)
        .where(
            and_(
                Message.content.ilike(f"%{q}%"),
                Message.type == MessageType.text,
                or_(
                    Message.sender_id == uid,
                    Message.receiver_id == uid,
                ),
            )
        )
        .order_by(desc(Message.created_at))
        .limit(50)
    )
    result = await db.execute(stmt)
    return [
        {
            "id": str(m.id),
            "sender_id": str(m.sender_id),
            "receiver_id": str(m.receiver_id) if m.receiver_id else None,
            "room_id": str(m.room_id) if m.room_id else None,
            "content": m.content,
            "created_at": m.created_at.isoformat(),
        }
        for m in result.scalars().all()
    ]


@router.get("/messages/{other_user_id}", response_model=list[MessageResponse])
async def list_messages(
    other_user_id: str,
    limit: int = Query(default=50, le=100),
    offset: int = Query(default=0, ge=0),
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    messages = await get_messages(db, user_id, other_user_id, limit, offset)
    return messages
