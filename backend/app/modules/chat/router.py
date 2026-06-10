from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user_id
from app.schemas.message import MessageResponse, ConversationResponse
from app.modules.chat.service import get_conversations, get_messages

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.get("/conversations", response_model=list[ConversationResponse])
async def list_conversations(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    return await get_conversations(db, user_id)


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
