import uuid

from sqlalchemy import select, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.friend import Friendship, FriendRequest, FriendRequestStatus


async def search_users(db: AsyncSession, query: str, current_user_id: str) -> list[User]:
    stmt = select(User).where(
        and_(
            User.id != uuid.UUID(current_user_id),
            or_(
                User.nickname.ilike(f"%{query}%"),
                User.email == query,
                User.phone == query,
            ),
        )
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def send_friend_request(db: AsyncSession, from_user_id: str, to_user_id: str) -> FriendRequest:
    from_uuid = uuid.UUID(from_user_id)
    to_uuid = uuid.UUID(to_user_id)

    if from_uuid == to_uuid:
        raise ValueError("Cannot send friend request to yourself")

    # Check if already friends
    existing = await db.execute(
        select(Friendship).where(
            and_(Friendship.user_id == from_uuid, Friendship.friend_id == to_uuid)
        )
    )
    if existing.scalar_one_or_none():
        raise ValueError("Already friends")

    # Check if pending request exists
    existing_req = await db.execute(
        select(FriendRequest).where(
            and_(
                FriendRequest.from_user_id == from_uuid,
                FriendRequest.to_user_id == to_uuid,
                FriendRequest.status == FriendRequestStatus.pending,
            )
        )
    )
    if existing_req.scalar_one_or_none():
        raise ValueError("Friend request already sent")

    req = FriendRequest(
        id=uuid.uuid4(),
        from_user_id=from_uuid,
        to_user_id=to_uuid,
    )
    db.add(req)
    await db.commit()
    await db.refresh(req)
    return req


async def get_pending_requests(db: AsyncSession, user_id: str) -> list[FriendRequest]:
    stmt = select(FriendRequest).where(
        and_(
            FriendRequest.to_user_id == uuid.UUID(user_id),
            FriendRequest.status == FriendRequestStatus.pending,
        )
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def accept_friend_request(db: AsyncSession, request_id: str, user_id: str) -> FriendRequest:
    stmt = select(FriendRequest).where(FriendRequest.id == uuid.UUID(request_id))
    result = await db.execute(stmt)
    req = result.scalar_one_or_none()
    if not req:
        raise ValueError("Friend request not found")
    if str(req.to_user_id) != user_id:
        raise ValueError("Not authorized")
    if req.status != FriendRequestStatus.pending:
        raise ValueError("Request already processed")

    req.status = FriendRequestStatus.accepted

    # Create bidirectional friendship
    friendship1 = Friendship(id=uuid.uuid4(), user_id=req.from_user_id, friend_id=req.to_user_id)
    friendship2 = Friendship(id=uuid.uuid4(), user_id=req.to_user_id, friend_id=req.from_user_id)
    db.add(friendship1)
    db.add(friendship2)

    await db.commit()
    await db.refresh(req)
    return req


async def reject_friend_request(db: AsyncSession, request_id: str, user_id: str) -> FriendRequest:
    stmt = select(FriendRequest).where(FriendRequest.id == uuid.UUID(request_id))
    result = await db.execute(stmt)
    req = result.scalar_one_or_none()
    if not req:
        raise ValueError("Friend request not found")
    if str(req.to_user_id) != user_id:
        raise ValueError("Not authorized")
    if req.status != FriendRequestStatus.pending:
        raise ValueError("Request already processed")

    req.status = FriendRequestStatus.rejected
    await db.commit()
    await db.refresh(req)
    return req


async def get_friends(db: AsyncSession, user_id: str) -> list[User]:
    stmt = (
        select(User)
        .join(Friendship, Friendship.friend_id == User.id)
        .where(Friendship.user_id == uuid.UUID(user_id))
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())
