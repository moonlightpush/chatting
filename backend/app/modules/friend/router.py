"""
好友路由（HTTP API 端点）
- 定义 /api/friends/ 下的所有接口
- 类比前端：相当于 API route handlers
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
# Query = URL 查询参数定义（如 /search?q=xxx 里的 q）

from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user_id
from app.schemas.friend import (
    FriendRequestSend,       # 发送好友申请的请求体格式
    FriendRequestResponse,   # 好友申请的响应格式
    FriendResponse,          # 好友信息的响应格式
    UserSearchResponse,      # 搜索用户的响应格式
)
from app.modules.friend.service import (
    search_users,
    send_friend_request,
    get_pending_requests,
    accept_friend_request,
    reject_friend_request,
    get_friends,
)

router = APIRouter(prefix="/api/friends", tags=["friends"])


@router.get("/search", response_model=list[UserSearchResponse])
async def search(
    q: str = Query(min_length=1),  # URL 参数：/api/friends/search?q=张三
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """搜索用户 GET /api/friends/search?q=xxx"""
    users = await search_users(db, q, user_id)
    return users


@router.get("", response_model=list[FriendResponse])
async def list_friends(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """获取我的好友列表 GET /api/friends"""
    friends = await get_friends(db, user_id)
    return friends


@router.post("/request", response_model=FriendRequestResponse, status_code=status.HTTP_201_CREATED)
async def create_friend_request(
    req: FriendRequestSend,  # 请求体：{to_user_id: "xxx"}
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """发送好友申请 POST /api/friends/request"""
    try:
        friend_req = await send_friend_request(db, user_id, str(req.to_user_id))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return friend_req


@router.get("/requests", response_model=list[FriendRequestResponse])
async def list_requests(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """获取收到的好友申请列表 GET /api/friends/requests"""
    requests = await get_pending_requests(db, user_id)
    return requests


@router.put("/request/{request_id}/accept", response_model=FriendRequestResponse)
async def accept_request(
    request_id: str,  # URL 路径参数（类似前端 React Router 的 :request_id）
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """接受好友申请 PUT /api/friends/request/:id/accept"""
    try:
        req = await accept_friend_request(db, request_id, user_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return req


@router.put("/request/{request_id}/reject", response_model=FriendRequestResponse)
async def reject_request(
    request_id: str,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """拒绝好友申请 PUT /api/friends/request/:id/reject"""
    try:
        req = await reject_friend_request(db, request_id, user_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return req
