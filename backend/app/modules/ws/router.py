"""
WebSocket 路由
- 处理实时消息的双向通信
- 类比前端：这就是后端的 WebSocket 服务器
  - 前端 new WebSocket('ws://localhost:8000/ws?token=xxx')
  - 后端这里接收连接、处理消息、转发给目标用户

整体流程：
  前端连接 → 验证 token → 加入在线列表 → 广播上线通知
  前端发消息 → 后端收到 → 存数据库 → 转发给接收方
  前端断开 → 移出在线列表 → 广播下线通知
"""

import uuid

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
# WebSocket = FastAPI 的 WebSocket 连接对象
# WebSocketDisconnect = 连接断开时的异常（类似前端的 ws.onclose）

from jose import JWTError, jwt
from sqlalchemy import select

from app.config import settings
from app.database import async_session
from app.models.message import Message, MessageType, MessageStatus
from app.models.friend import Friendship
from app.modules.ws.manager import manager

router = APIRouter()


async def get_user_id_from_ws(websocket: WebSocket) -> str | None:
    """
    从 WebSocket 连接的 URL 参数中验证 token
    - 前端连接时：new WebSocket('ws://host/ws?token=xxx')
    - 这里从 ?token=xxx 取出 token 并验证
    - 类似 HTTP 的 Authorization header，但 WebSocket 不支持自定义 header，所以用 query param
    """
    token = websocket.query_params.get("token")
    if not token:
        return None
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=["HS256"])
        return payload.get("sub")
    except JWTError:
        return None


async def broadcast_status_to_friends(user_id: str, status: str):
    """
    向该用户的所有好友广播状态变化
    - 用户上线/下线时调用
    - 好友收到后可以更新对方的在线状态图标
    - 类比前端：好友列表里名字旁边的绿点/灰点
    """
    async with async_session() as db:
        # 查出该用户的所有好友 ID
        result = await db.execute(
            select(Friendship.friend_id).where(Friendship.user_id == uuid.UUID(user_id))
        )
        friend_ids = [str(row[0]) for row in result.all()]

    # 给每个在线好友发送状态变化通知
    for friend_id in friend_ids:
        await manager.send_to_user(friend_id, {
            "type": "status_change",
            "user_id": user_id,
            "status": status,
        })


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket 主端点
    - 前端连接到 ws://host/ws?token=xxx
    - 验证身份后进入消息循环，持续监听前端发来的消息
    - 根据 type 字段分发到不同的处理函数
    """
    # 1. 验证身份
    user_id = await get_user_id_from_ws(websocket)
    if not user_id:
        await websocket.close(code=4001, reason="Unauthorized")
        return

    # 2. 连接成功，加入在线列表，通知好友
    await manager.connect(user_id, websocket)
    await broadcast_status_to_friends(user_id, "online")

    try:
        # 3. 消息循环（持续监听，直到断开）
        while True:
            data = await websocket.receive_json()  # 等待前端发来的 JSON 消息
            msg_type = data.get("type")

            if msg_type == "private_msg":
                # 私聊消息：{type: "private_msg", to: "user_id", content: {type: "text", text: "hi"}}
                await handle_private_message(user_id, data)
            elif msg_type == "room_msg":
                # 群聊消息：{type: "room_msg", room_id: "xxx", content: {type: "text", text: "hi"}}
                await handle_room_message(user_id, data)
            elif msg_type == "typing":
                # 正在输入提示：{type: "typing", to: "user_id"}
                to_user = data.get("to")
                if to_user:
                    await manager.send_to_user(to_user, {
                        "type": "typing",
                        "from": user_id,
                    })
    except WebSocketDisconnect:
        # 4. 连接断开，清理并通知好友
        await manager.disconnect(user_id)
        await broadcast_status_to_friends(user_id, "offline")


async def handle_private_message(sender_id: str, data: dict):
    """
    处理私聊消息
    1. 解析消息内容
    2. 存入数据库（持久化）
    3. 转发给接收方（如果在线）
    4. 给发送方确认（message_sent）
    """
    to_user_id = data.get("to")
    content = data.get("content", {})
    msg_text = content.get("text", "")
    msg_type = content.get("type", "text")

    # 存入数据库
    async with async_session() as db:
        message = Message(
            id=uuid.uuid4(),
            sender_id=uuid.UUID(sender_id),
            receiver_id=uuid.UUID(to_user_id),
            type=MessageType(msg_type),
            content=msg_text,
            status=MessageStatus.sent,
        )
        db.add(message)
        await db.commit()
        await db.refresh(message)

    # 转发给接收方
    await manager.send_to_user(to_user_id, {
        "type": "new_message",
        "message": {
            "id": str(message.id),
            "sender_id": sender_id,
            "receiver_id": to_user_id,
            "type": msg_type,
            "content": msg_text,
            "created_at": message.created_at.isoformat(),
        },
    })

    # 给发送方确认（前端收到后展示"已发送"状态）
    await manager.send_to_user(sender_id, {
        "type": "message_sent",
        "message": {
            "id": str(message.id),
            "sender_id": sender_id,
            "receiver_id": to_user_id,
            "type": msg_type,
            "content": msg_text,
            "created_at": message.created_at.isoformat(),
        },
    })


async def handle_room_message(sender_id: str, data: dict):
    """
    处理群聊消息
    1. 存入数据库
    2. 查出群内所有成员
    3. 广播给每个成员
    4. 检测是否 @AI助手，如果是则调用 AI 回复
    """
    room_id = data.get("room_id")
    content = data.get("content", {})
    msg_text = content.get("text", "")
    msg_type = content.get("type", "text")

    # 存入数据库 + 获取群成员列表
    async with async_session() as db:
        from app.models.room import RoomMember
        from sqlalchemy import select

        message = Message(
            id=uuid.uuid4(),
            sender_id=uuid.UUID(sender_id),
            room_id=uuid.UUID(room_id),
            type=MessageType(msg_type),
            content=msg_text,
            status=MessageStatus.sent,
        )
        db.add(message)
        await db.commit()
        await db.refresh(message)

        # 查出这个群的所有成员 ID
        result = await db.execute(
            select(RoomMember.user_id).where(RoomMember.room_id == uuid.UUID(room_id))
        )
        member_ids = [str(row[0]) for row in result.all()]

    # 广播给所有群成员（包括发送者自己，让 TA 也能看到消息 ID 和时间戳）
    msg_data = {
        "type": "new_message",
        "message": {
            "id": str(message.id),
            "sender_id": sender_id,
            "room_id": room_id,
            "type": msg_type,
            "content": msg_text,
            "created_at": message.created_at.isoformat(),
        },
    }
    for member_id in member_ids:
        await manager.send_to_user(member_id, msg_data)

    # 检测 @AI助手 触发
    # 前端用户在群里输入 "@AI助手 今天天气怎么样"，后端检测到后自动调用 AI
    if msg_text.strip().startswith("@AI助手"):
        question = msg_text.strip().removeprefix("@AI助手").strip()
        if question:
            from app.modules.bot.service import get_bot_context, save_bot_message, get_bot_reply

            async with async_session() as bot_db:
                # 获取该用户的 AI 对话上下文（最近 20 轮）
                context = await get_bot_context(bot_db, sender_id)
                # 调用 AI 获取回复
                reply = await get_bot_reply(question, context)
                # 保存对话历史
                await save_bot_message(bot_db, sender_id, "user", question, room_id)
                await save_bot_message(bot_db, sender_id, "assistant", reply, room_id)

                # 把 AI 回复也存入消息表（用固定的 bot user_id）
                bot_message = Message(
                    id=uuid.uuid4(),
                    sender_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),  # AI 的固定 ID
                    room_id=uuid.UUID(room_id),
                    type=MessageType.text,
                    content=reply,
                    status=MessageStatus.sent,
                )
                bot_db.add(bot_message)
                await bot_db.commit()
                await bot_db.refresh(bot_message)

            # 广播 AI 回复给所有群成员
            bot_msg_data = {
                "type": "new_message",
                "message": {
                    "id": str(bot_message.id),
                    "sender_id": "00000000-0000-0000-0000-000000000001",
                    "room_id": room_id,
                    "type": "text",
                    "content": reply,
                    "created_at": bot_message.created_at.isoformat(),
                },
            }
            for member_id in member_ids:
                await manager.send_to_user(member_id, bot_msg_data)
