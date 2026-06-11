"""
好友服务层（业务逻辑）
- 搜索用户、发送/接受/拒绝好友申请、获取好友列表
- 类比前端：相当于 services/friends.ts 里的函数
"""

import uuid

from sqlalchemy import select, or_, and_
# select = 构造 SELECT 查询（类似前端从数组中 filter/find）
# or_ = SQL 的 OR 条件（类似 JS 的 ||）
# and_ = SQL 的 AND 条件（类似 JS 的 &&）

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.friend import Friendship, FriendRequest, FriendRequestStatus


async def search_users(db: AsyncSession, query: str, current_user_id: str) -> list[User]:
    """
    搜索用户（排除自己）
    - 按昵称模糊匹配 OR 精确匹配邮箱 OR 精确匹配手机号
    - 类比前端：users.filter(u => u.id !== me && (u.name.includes(q) || u.email === q))
    """
    stmt = select(User).where(
        and_(
            User.id != uuid.UUID(current_user_id),  # 排除自己
            or_(
                User.nickname.ilike(f"%{query}%"),   # 昵称模糊搜索（不区分大小写）
                User.email == query,                  # 邮箱精确匹配
                User.phone == query,                  # 手机号精确匹配
            ),
        )
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def send_friend_request(db: AsyncSession, from_user_id: str, to_user_id: str) -> FriendRequest:
    """
    发送好友申请
    1. 不能给自己发
    2. 不能给已经是好友的人发
    3. 不能重复发送待处理的申请
    """
    from_uuid = uuid.UUID(from_user_id)
    to_uuid = uuid.UUID(to_user_id)

    if from_uuid == to_uuid:
        raise ValueError("Cannot send friend request to yourself")

    # 检查是否已经是好友
    existing = await db.execute(
        select(Friendship).where(
            and_(Friendship.user_id == from_uuid, Friendship.friend_id == to_uuid)
        )
    )
    if existing.scalar_one_or_none():
        raise ValueError("Already friends")

    # 检查是否已有待处理的申请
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

    # 创建好友申请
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
    """获取发给我的待处理好友申请"""
    stmt = select(FriendRequest).where(
        and_(
            FriendRequest.to_user_id == uuid.UUID(user_id),
            FriendRequest.status == FriendRequestStatus.pending,
        )
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def accept_friend_request(db: AsyncSession, request_id: str, user_id: str) -> FriendRequest:
    """
    接受好友申请
    1. 查找申请记录
    2. 验证只有接收方能操作
    3. 修改状态为 accepted
    4. 创建双向好友关系（A→B + B→A）
    """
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

    # 创建双向好友关系（这样双方都能在"我的好友"里看到对方）
    friendship1 = Friendship(id=uuid.uuid4(), user_id=req.from_user_id, friend_id=req.to_user_id)
    friendship2 = Friendship(id=uuid.uuid4(), user_id=req.to_user_id, friend_id=req.from_user_id)
    db.add(friendship1)
    db.add(friendship2)

    await db.commit()
    await db.refresh(req)
    return req


async def reject_friend_request(db: AsyncSession, request_id: str, user_id: str) -> FriendRequest:
    """拒绝好友申请（只修改状态为 rejected）"""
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
    """
    获取好友列表
    - JOIN Friendship 表找到我的所有好友 ID，再关联 User 表拿到信息
    - 类比前端：
      const friendIds = friendships.filter(f => f.user_id === me).map(f => f.friend_id)
      const friends = users.filter(u => friendIds.includes(u.id))
    """
    stmt = (
        select(User)
        .join(Friendship, Friendship.friend_id == User.id)
        .where(Friendship.user_id == uuid.UUID(user_id))
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())
