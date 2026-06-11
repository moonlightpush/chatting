"""
群聊路由（HTTP API 端点）
- 定义 /api/rooms/ 下的所有接口
- 群聊的增删改查 + 成员管理
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user_id
from app.schemas.room import RoomCreateRequest, RoomResponse, RoomMemberResponse, RoomUpdateRequest
from app.schemas.message import MessageResponse
from app.modules.room.service import (
    create_room,
    get_user_rooms,
    search_rooms,
    join_room,
    leave_room,
    get_room_members,
    get_room_messages,
    update_room,
    remove_member,
)

router = APIRouter(prefix="/api/rooms", tags=["rooms"])


@router.post("", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
async def create(
    req: RoomCreateRequest,  # 请求体：{name: "我的群", description?: "描述"}
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """创建群聊 POST /api/rooms"""
    room = await create_room(db, user_id, req.name, req.description)
    return room


@router.get("", response_model=list[RoomResponse])
async def list_rooms(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """获取我加入的所有群聊 GET /api/rooms"""
    return await get_user_rooms(db, user_id)


@router.get("/search", response_model=list[RoomResponse])
async def search(
    q: str = Query(min_length=1),
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """搜索群聊 GET /api/rooms/search?q=xxx"""
    return await search_rooms(db, q)


@router.post("/{room_id}/join", status_code=status.HTTP_200_OK)
async def join(
    room_id: str,  # URL 路径参数
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """加入群聊 POST /api/rooms/:room_id/join"""
    try:
        await join_room(db, room_id, user_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return {"detail": "Joined"}


@router.post("/{room_id}/leave", status_code=status.HTTP_200_OK)
async def leave(
    room_id: str,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """退出群聊 POST /api/rooms/:room_id/leave"""
    try:
        await leave_room(db, room_id, user_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return {"detail": "Left"}


@router.get("/{room_id}/members", response_model=list[RoomMemberResponse])
async def members(
    room_id: str,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """获取群成员列表 GET /api/rooms/:room_id/members"""
    return await get_room_members(db, room_id)


@router.get("/{room_id}/messages", response_model=list[MessageResponse])
async def messages(
    room_id: str,
    limit: int = Query(default=50, le=100),
    offset: int = Query(default=0, ge=0),
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """获取群聊消息记录 GET /api/rooms/:room_id/messages?limit=50&offset=0"""
    return await get_room_messages(db, room_id, limit, offset)


@router.put("/{room_id}", response_model=RoomResponse)
async def update(
    room_id: str,
    req: RoomUpdateRequest,  # 请求体：{name?: "新群名", description?: "新描述"}
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """修改群信息 PUT /api/rooms/:room_id（仅群主/管理员）"""
    try:
        room = await update_room(db, room_id, user_id, req.name, req.description)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
    return room


@router.delete("/{room_id}/members/{target_user_id}", status_code=status.HTTP_200_OK)
async def kick_member(
    room_id: str,
    target_user_id: str,  # 被踢的人的 user_id
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """踢人 DELETE /api/rooms/:room_id/members/:target_user_id（仅群主/管理员）"""
    try:
        await remove_member(db, room_id, target_user_id, user_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
    return {"detail": "Member removed"}
