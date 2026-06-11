from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user_id
from app.modules.bot.service import get_bot_context, save_bot_message, get_bot_reply

router = APIRouter(prefix="/api/bot", tags=["bot"])

BOT_USER_ID = "00000000-0000-0000-0000-000000000001"


@router.post("/chat")
async def chat_with_bot(
    body: dict,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    message = body.get("message", "")
    if not message.strip():
        return {"reply": "请输入消息"}

    # Save user message
    await save_bot_message(db, user_id, "user", message)

    # Get context
    context = await get_bot_context(db, user_id)

    # Get reply
    reply = await get_bot_reply(message, context)

    # Save bot reply
    await save_bot_message(db, user_id, "assistant", reply)

    return {"reply": reply}
