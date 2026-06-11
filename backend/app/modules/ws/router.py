import uuid

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from jose import JWTError, jwt
from sqlalchemy import select

from app.config import settings
from app.database import async_session
from app.models.message import Message, MessageType, MessageStatus
from app.models.friend import Friendship
from app.modules.ws.manager import manager

router = APIRouter()


async def get_user_id_from_ws(websocket: WebSocket) -> str | None:
    token = websocket.query_params.get("token")
    if not token:
        return None
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=["HS256"])
        return payload.get("sub")
    except JWTError:
        return None


async def broadcast_status_to_friends(user_id: str, status: str):
    async with async_session() as db:
        result = await db.execute(
            select(Friendship.friend_id).where(Friendship.user_id == uuid.UUID(user_id))
        )
        friend_ids = [str(row[0]) for row in result.all()]

    for friend_id in friend_ids:
        await manager.send_to_user(friend_id, {
            "type": "status_change",
            "user_id": user_id,
            "status": status,
        })


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    user_id = await get_user_id_from_ws(websocket)
    if not user_id:
        await websocket.close(code=4001, reason="Unauthorized")
        return

    await manager.connect(user_id, websocket)
    await broadcast_status_to_friends(user_id, "online")

    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type")

            if msg_type == "private_msg":
                await handle_private_message(user_id, data)
            elif msg_type == "room_msg":
                await handle_room_message(user_id, data)
            elif msg_type == "typing":
                to_user = data.get("to")
                if to_user:
                    await manager.send_to_user(to_user, {
                        "type": "typing",
                        "from": user_id,
                    })
    except WebSocketDisconnect:
        await manager.disconnect(user_id)
        await broadcast_status_to_friends(user_id, "offline")


async def handle_private_message(sender_id: str, data: dict):
    to_user_id = data.get("to")
    content = data.get("content", {})
    msg_text = content.get("text", "")
    msg_type = content.get("type", "text")

    # Store message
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

    # Send to recipient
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

    # Send confirmation to sender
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
    room_id = data.get("room_id")
    content = data.get("content", {})
    msg_text = content.get("text", "")
    msg_type = content.get("type", "text")

    # Store message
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

        # Get room members
        result = await db.execute(
            select(RoomMember.user_id).where(RoomMember.room_id == uuid.UUID(room_id))
        )
        member_ids = [str(row[0]) for row in result.all()]

    # Broadcast to all room members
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

    # Check for bot @trigger
    if msg_text.strip().startswith("@AI助手"):
        question = msg_text.strip().removeprefix("@AI助手").strip()
        if question:
            from app.modules.bot.service import get_bot_context, save_bot_message, get_bot_reply

            async with async_session() as bot_db:
                context = await get_bot_context(bot_db, sender_id)
                reply = await get_bot_reply(question, context)
                await save_bot_message(bot_db, sender_id, "user", question, room_id)
                await save_bot_message(bot_db, sender_id, "assistant", reply, room_id)

                # Save bot message to messages table
                bot_message = Message(
                    id=uuid.uuid4(),
                    sender_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),
                    room_id=uuid.UUID(room_id),
                    type=MessageType.text,
                    content=reply,
                    status=MessageStatus.sent,
                )
                bot_db.add(bot_message)
                await bot_db.commit()
                await bot_db.refresh(bot_message)

            # Broadcast bot reply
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
