from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user_id
from app.schemas.friend import (
    FriendRequestSend,
    FriendRequestResponse,
    FriendResponse,
    UserSearchResponse,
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
    q: str = Query(min_length=1),
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    users = await search_users(db, q, user_id)
    return users


@router.get("", response_model=list[FriendResponse])
async def list_friends(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    friends = await get_friends(db, user_id)
    return friends


@router.post("/request", response_model=FriendRequestResponse, status_code=status.HTTP_201_CREATED)
async def create_friend_request(
    req: FriendRequestSend,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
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
    requests = await get_pending_requests(db, user_id)
    return requests


@router.put("/request/{request_id}/accept", response_model=FriendRequestResponse)
async def accept_request(
    request_id: str,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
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
    try:
        req = await reject_friend_request(db, request_id, user_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return req
