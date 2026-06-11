"""
AI 机器人路由
- 定义 /api/bot/ 下的接口
- 独立的 AI 对话接口（不通过 WebSocket，用普通 HTTP 请求）
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user_id
from app.modules.bot.service import get_bot_context, save_bot_message, get_bot_reply

router = APIRouter(prefix="/api/bot", tags=["bot"])

# AI 机器人的固定 user_id（用于在消息表中标识 AI 发送的消息）
BOT_USER_ID = "00000000-0000-0000-0000-000000000001"


@router.post("/chat")
async def chat_with_bot(
    body: dict,  # 请求体：{message: "你好"}
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    和 AI 机器人对话 POST /api/bot/chat
    工作流程：
    1. 前端发送 {message: "今天天气怎么样"}
    2. 保存用户消息到对话历史
    3. 获取最近 20 轮上下文
    4. 调用 AI 模型获取回复
    5. 保存 AI 回复到对话历史
    6. 返回 {reply: "AI 的回复内容"}

    类比前端：
    const res = await fetch('/api/bot/chat', {
      method: 'POST',
      body: JSON.stringify({ message: '你好' })
    })
    const { reply } = await res.json()
    """
    message = body.get("message", "")
    if not message.strip():
        return {"reply": "请输入消息"}

    # 保存用户的消息
    await save_bot_message(db, user_id, "user", message)

    # 获取上下文（最近 20 轮对话）
    context = await get_bot_context(db, user_id)

    # 调用 AI 获取回复
    reply = await get_bot_reply(message, context)

    # 保存 AI 的回复
    await save_bot_message(db, user_id, "assistant", reply)

    return {"reply": reply}
