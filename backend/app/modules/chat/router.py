"""
聊天路由（HTTP API 端点）
- 定义 /api/chat/ 下的接口（会话列表、消息记录、搜索）
"""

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
    """
    获取会话列表 GET /api/chat/conversations
    - 返回所有和我聊过天的人，附带最后一条消息
    - 前端用来渲染聊天列表页
    """
    return await get_conversations(db, user_id)


@router.get("/search")
async def search_messages(
    q: str = Query(min_length=1),  # 搜索关键词
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    搜索消息 GET /api/chat/search?q=xxx
    - 在我的所有文字消息中搜索包含关键词的内容
    - 只搜文字消息（不搜图片/语音）
    """
    uid = uuid.UUID(user_id)
    stmt = (
        select(Message)
        .where(
            and_(
                Message.content.ilike(f"%{q}%"),    # 内容包含关键词
                Message.type == MessageType.text,    # 只搜文字消息
                or_(
                    Message.sender_id == uid,        # 我发的
                    Message.receiver_id == uid,      # 发给我的
                ),
            )
        )
        .order_by(desc(Message.created_at))
        .limit(50)  # 最多返回 50 条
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
    other_user_id: str,                       # URL 路径参数：对方的 user_id
    limit: int = Query(default=50, le=100),   # 每页条数（最多 100）
    offset: int = Query(default=0, ge=0),     # 跳过条数（分页用）
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    获取私聊记录 GET /api/chat/messages/:other_user_id?limit=50&offset=0
    - 前端进入聊天页时调用
    - 支持分页加载（上滑加载更多）
    """
    messages = await get_messages(db, user_id, other_user_id, limit, offset)
    return messages
