"""
AI 机器人服务层
- 管理对话上下文、调用 LLM、保存对话历史
- 类比前端：相当于 services/ai.ts
"""

import uuid

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.bot import BotConversation, BotRole


async def get_bot_context(db: AsyncSession, user_id: str, limit: int = 20) -> list[dict]:
    """
    获取用户的 AI 对话上下文（最近 20 轮）
    - 查询最近的对话记录，按时间倒序取 20 条，再反转成正序
    - 作为 AI 的"记忆"传给模型，让 AI 知道之前聊了什么
    - 类比前端：chatHistory.slice(-20)
    """
    uid = uuid.UUID(user_id)
    result = await db.execute(
        select(BotConversation)
        .where(BotConversation.user_id == uid)
        .order_by(desc(BotConversation.created_at))
        .limit(limit)
    )
    rows = list(result.scalars().all())
    rows.reverse()  # 倒序查询后反转，变回时间正序
    return [{"role": r.role.value, "content": r.content} for r in rows]


async def save_bot_message(db: AsyncSession, user_id: str, role: str, content: str, room_id: str | None = None):
    """
    保存一条 AI 对话记录
    - role 为 "user"（用户说的）或 "assistant"（AI 回复的）
    - 下次对话时会被 get_bot_context 取出，提供上下文
    """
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
    """
    调用 AI 模型获取回复
    - 使用 litellm 库统一调用各种模型（OpenAI/Claude/通义/DeepSeek）
    - 如果没配置 API Key，走回显模式（把用户消息原样返回）
    - 类比前端：await fetch('https://api.openai.com/v1/chat/completions', ...)
    """
    # 未配置 API Key → 回显模式（方便开发测试）
    if not settings.ai_api_key:
        return f"[AI Bot] 收到你的消息：「{user_message}」\n\n（AI 未配置 API Key，当前为回显模式）"

    try:
        import litellm
        # litellm 是一个统一接口库，用同一套代码调用不同的 AI 模型
        # 类比前端：相当于一个 adapter，把不同 AI 的 API 差异抹平

        messages = [
            {"role": "system", "content": "你是 ChatX 的 AI 助手，用中文简洁友好地回复用户。"},
            *context,  # 历史对话（最近 20 轮）
            {"role": "user", "content": user_message},  # 当前问题
        ]
        response = await litellm.acompletion(
            model=f"{settings.ai_model_provider}/{settings.ai_model_name}",  # 如 "openai/gpt-4o-mini"
            messages=messages,
            api_key=settings.ai_api_key,
            api_base=settings.ai_base_url or None,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"[AI Bot] 抱歉，处理出错了：{str(e)[:100]}"
