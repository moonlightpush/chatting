import uuid

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.room import Room, RoomMember, RoomRole
from app.models.user import User
from app.models.message import Message


async def create_room(db: AsyncSession, owner_id: str, name: str, description: str | None = None) -> Room:
    """创建群聊
    - 创建一个新的 Room 记录（相当于前端 new 一个群对象）
    - 同时把创建者加为群成员，角色设为 owner（群主）
    - db.add() = 告诉数据库"我要插入这条数据"
    - db.commit() = 真正执行写入（类似前端的 submit）
    - db.refresh() = 写入后重新读取最新数据（拿到数据库自动生成的字段）
    """
    room = Room(
        id=uuid.uuid4(),           # 生成唯一 ID（类似前端的 uuid()）
        name=name,
        description=description,
        owner_id=uuid.UUID(owner_id),
    )
    db.add(room)                   # 把 room 放入待写入队列

    # 同时创建群成员记录，把创建者设为群主
    member = RoomMember(
        id=uuid.uuid4(),
        room_id=room.id,
        user_id=uuid.UUID(owner_id),
        role=RoomRole.owner,       # 枚举值：owner / admin / member
    )
    db.add(member)

    await db.commit()              # 提交事务，数据真正写入数据库
    await db.refresh(room)         # 刷新拿到完整数据（含 created_at 等）
    return room


async def get_user_rooms(db: AsyncSession, user_id: str) -> list[Room]:
    """获取用户加入的所有群聊
    - JOIN 操作：把 Room 表和 RoomMember 表关联起来
    - WHERE 条件：只要 RoomMember 里 user_id 匹配的
    - 类比前端：rooms.filter(room => room.members.includes(userId))
    """
    stmt = (
        select(Room)                                    # SELECT * FROM rooms
        .join(RoomMember, RoomMember.room_id == Room.id)  # JOIN room_members ON ...
        .where(RoomMember.user_id == uuid.UUID(user_id))  # WHERE user_id = xxx
    )
    result = await db.execute(stmt)    # 执行查询
    return list(result.scalars().all())  # 把结果转成列表返回


async def search_rooms(db: AsyncSession, query: str) -> list[Room]:
    """按名称模糊搜索群聊
    - ilike = 不区分大小写的模糊匹配（类似前端的 name.toLowerCase().includes(query)）
    - %query% 表示名称中任意位置包含 query
    """
    stmt = select(Room).where(Room.name.ilike(f"%{query}%"))
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def join_room(db: AsyncSession, room_id: str, user_id: str) -> RoomMember:
    """加入群聊
    1. 先检查群是否存在
    2. 再检查是否已经是成员（防止重复加入）
    3. 都通过后，创建成员记录，角色为普通 member
    """
    rid = uuid.UUID(room_id)
    uid = uuid.UUID(user_id)

    # 检查群聊是否存在
    room_result = await db.execute(select(Room).where(Room.id == rid))
    if not room_result.scalar_one_or_none():
        raise ValueError("Room not found")

    # 检查是否已经是成员
    existing = await db.execute(
        select(RoomMember).where(and_(RoomMember.room_id == rid, RoomMember.user_id == uid))
    )
    if existing.scalar_one_or_none():
        raise ValueError("Already a member")

    # 创建成员记录
    member = RoomMember(id=uuid.uuid4(), room_id=rid, user_id=uid, role=RoomRole.member)
    db.add(member)
    await db.commit()
    await db.refresh(member)
    return member


async def leave_room(db: AsyncSession, room_id: str, user_id: str):
    """退出群聊
    - 如果是群主退出，把群主转给最早加入的成员
    - 如果是最后一个人退出，直接删除群聊
    - 普通成员退出就直接删除成员记录
    """
    rid = uuid.UUID(room_id)
    uid = uuid.UUID(user_id)

    # 查找该用户的成员记录
    result = await db.execute(
        select(RoomMember).where(and_(RoomMember.room_id == rid, RoomMember.user_id == uid))
    )
    member = result.scalar_one_or_none()
    if not member:
        raise ValueError("Not a member")

    if member.role == RoomRole.owner:
        # 群主退出 → 找到最早加入的其他成员，转让群主
        next_owner_result = await db.execute(
            select(RoomMember)
            .where(and_(RoomMember.room_id == rid, RoomMember.user_id != uid))
            .order_by(RoomMember.created_at)   # 按加入时间排序
            .limit(1)                           # 只取第一个（最早的）
        )
        next_owner = next_owner_result.scalar_one_or_none()
        if next_owner:
            # 有其他成员 → 转让群主
            next_owner.role = RoomRole.owner
            room_result = await db.execute(select(Room).where(Room.id == rid))
            room = room_result.scalar_one()
            room.owner_id = next_owner.user_id
        else:
            # 没有其他成员了 → 删除整个群
            room_result = await db.execute(select(Room).where(Room.id == rid))
            room = room_result.scalar_one()
            await db.delete(room)

    # 删除该成员的记录
    await db.delete(member)
    await db.commit()


async def get_room_members(db: AsyncSession, room_id: str) -> list[dict]:
    """获取群成员列表
    - JOIN User 表拿到昵称、头像等信息
    - 返回格式类似前端的 [{user_id, nickname, avatar_url, role, status}, ...]
    """
    stmt = (
        select(User, RoomMember.role)                    # 同时查 User 和角色
        .join(RoomMember, RoomMember.user_id == User.id) # 关联成员表和用户表
        .where(RoomMember.room_id == uuid.UUID(room_id)) # 只要这个群的
    )
    result = await db.execute(stmt)
    members = []
    for user, role in result.all():
        members.append({
            "user_id": user.id,
            "nickname": user.nickname,
            "avatar_url": user.avatar_url,
            "role": role.value,                          # owner / admin / member
            "status": user.status.value if user.status else "offline",
        })
    return members


async def get_room_messages(db: AsyncSession, room_id: str, limit: int = 50, offset: int = 0) -> list[Message]:
    """获取群聊消息记录
    - limit = 每次取多少条（分页大小，默认 50）
    - offset = 跳过多少条（用于"加载更多"）
    - order_by desc = 按时间倒序（最新消息在前）
    - 类比前端：messages.sort((a,b) => b.time - a.time).slice(offset, offset + limit)
    """
    from sqlalchemy import desc
    stmt = (
        select(Message)
        .where(Message.room_id == uuid.UUID(room_id))
        .order_by(desc(Message.created_at))
        .offset(offset)
        .limit(limit)
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def update_room(db: AsyncSession, room_id: str, user_id: str, name: str | None = None, description: str | None = None) -> Room:
    """修改群信息（群名、描述）
    - 只有群主或管理员才能修改（权限检查）
    - 类比前端：if (user.role === 'member') throw new Error('无权限')
    """
    rid = uuid.UUID(room_id)
    uid = uuid.UUID(user_id)

    # 权限检查：查询操作者的角色
    member_result = await db.execute(
        select(RoomMember).where(and_(RoomMember.room_id == rid, RoomMember.user_id == uid))
    )
    member = member_result.scalar_one_or_none()
    if not member or member.role == RoomRole.member:
        raise ValueError("Not authorized")  # 普通成员无权修改

    # 查找群聊记录
    room_result = await db.execute(select(Room).where(Room.id == rid))
    room = room_result.scalar_one_or_none()
    if not room:
        raise ValueError("Room not found")

    # 更新字段（只更新传了值的字段）
    if name is not None:
        room.name = name
    if description is not None:
        room.description = description

    await db.commit()
    await db.refresh(room)
    return room


async def remove_member(db: AsyncSession, room_id: str, target_user_id: str, actor_id: str):
    """踢人（移除群成员）
    权限规则：
    - 群主可以踢任何人
    - 管理员只能踢普通成员（不能踢群主和其他管理员）
    - 普通成员不能踢人
    """
    rid = uuid.UUID(room_id)
    actor_uid = uuid.UUID(actor_id)
    target_uid = uuid.UUID(target_user_id)

    # 检查操作者权限
    actor_result = await db.execute(
        select(RoomMember).where(and_(RoomMember.room_id == rid, RoomMember.user_id == actor_uid))
    )
    actor_member = actor_result.scalar_one_or_none()
    if not actor_member or actor_member.role == RoomRole.member:
        raise ValueError("Not authorized")

    # 检查被踢的人是否在群里
    target_result = await db.execute(
        select(RoomMember).where(and_(RoomMember.room_id == rid, RoomMember.user_id == target_uid))
    )
    target_member = target_result.scalar_one_or_none()
    if not target_member:
        raise ValueError("Member not found")

    # 管理员不能踢群主或其他管理员
    if actor_member.role == RoomRole.admin and target_member.role != RoomRole.member:
        raise ValueError("Not authorized to remove this member")

    await db.delete(target_member)  # 删除成员记录 = 踢出群聊
    await db.commit()
