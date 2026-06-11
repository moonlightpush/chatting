import uuid

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.bot import BotConversation, BotRole


async def get_bot_context(db: AsyncSession, user_id: str, limit: int = 20) -> list[dict]:
    uid = uuid.UUID(user_id)
    result = await db.execute(
        select(BotConversation)
        .where(BotConversation.user_id == uid)
        .order_by(desc(BotConversation.created_at))
        .limit(limit)
    )
    rows = list(result.scalars().all())
    rows.reverse()
    return [{"role": r.role.value, "content": r.content} for r in rows]


async def save_bot_message(db: AsyncSession, user_id: str, role: str, content: str, room_id: str | None = None):
    msg = BotConversation(
        id=uuid.uuid4(),
        user_id=uuid.UUID(user_id),
        role=BotRole(role),
        content=content,
        room_id=uuid.UUID(room_id) if room_id else None,
    )
    db.add(msg)
    await db.commit()


async def get_bot_reply(user_message: str, context: list[dict]) -> str:
    """Call LLM via litellm. Falls back to echo if no API key configured."""
    if not settings.ai_api_key:
        return f"[AI Bot] 收到你的消息：「{user_message}」\n\n（AI 未配置 API Key，当前为回显模式）"

    try:
        import litellm
        messages = [
            {"role": "system", "content": "你是 ChatX 的 AI 助手，用中文简洁友好地回复用户。"},
            *context,
            {"role": "user", "content": user_message},
        ]
        response = await litellm.acompletion(
            model=f"{settings.ai_model_provider}/{settings.ai_model_name}",
            messages=messages,
            api_key=settings.ai_api_key,
            api_base=settings.ai_base_url or None,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"[AI Bot] 抱歉，处理出错了：{str(e)[:100]}"
