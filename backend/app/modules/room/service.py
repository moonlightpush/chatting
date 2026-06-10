import uuid

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.room import Room, RoomMember, RoomRole
from app.models.user import User
from app.models.message import Message


async def create_room(db: AsyncSession, owner_id: str, name: str, description: str | None = None) -> Room:
    room = Room(
        id=uuid.uuid4(),
        name=name,
        description=description,
        owner_id=uuid.UUID(owner_id),
    )
    db.add(room)

    member = RoomMember(
        id=uuid.uuid4(),
        room_id=room.id,
        user_id=uuid.UUID(owner_id),
        role=RoomRole.owner,
    )
    db.add(member)

    await db.commit()
    await db.refresh(room)
    return room


async def get_user_rooms(db: AsyncSession, user_id: str) -> list[Room]:
    stmt = (
        select(Room)
        .join(RoomMember, RoomMember.room_id == Room.id)
        .where(RoomMember.user_id == uuid.UUID(user_id))
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def search_rooms(db: AsyncSession, query: str) -> list[Room]:
    stmt = select(Room).where(Room.name.ilike(f"%{query}%"))
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def join_room(db: AsyncSession, room_id: str, user_id: str) -> RoomMember:
    rid = uuid.UUID(room_id)
    uid = uuid.UUID(user_id)

    # Check room exists
    room_result = await db.execute(select(Room).where(Room.id == rid))
    if not room_result.scalar_one_or_none():
        raise ValueError("Room not found")

    # Check not already member
    existing = await db.execute(
        select(RoomMember).where(and_(RoomMember.room_id == rid, RoomMember.user_id == uid))
    )
    if existing.scalar_one_or_none():
        raise ValueError("Already a member")

    member = RoomMember(id=uuid.uuid4(), room_id=rid, user_id=uid, role=RoomRole.member)
    db.add(member)
    await db.commit()
    await db.refresh(member)
    return member


async def leave_room(db: AsyncSession, room_id: str, user_id: str):
    rid = uuid.UUID(room_id)
    uid = uuid.UUID(user_id)

    result = await db.execute(
        select(RoomMember).where(and_(RoomMember.room_id == rid, RoomMember.user_id == uid))
    )
    member = result.scalar_one_or_none()
    if not member:
        raise ValueError("Not a member")

    if member.role == RoomRole.owner:
        # Transfer ownership to earliest member
        next_owner_result = await db.execute(
            select(RoomMember)
            .where(and_(RoomMember.room_id == rid, RoomMember.user_id != uid))
            .order_by(RoomMember.created_at)
            .limit(1)
        )
        next_owner = next_owner_result.scalar_one_or_none()
        if next_owner:
            next_owner.role = RoomRole.owner
            room_result = await db.execute(select(Room).where(Room.id == rid))
            room = room_result.scalar_one()
            room.owner_id = next_owner.user_id
        else:
            # Last member leaving — delete room
            room_result = await db.execute(select(Room).where(Room.id == rid))
            room = room_result.scalar_one()
            await db.delete(room)

    await db.delete(member)
    await db.commit()


async def get_room_members(db: AsyncSession, room_id: str) -> list[dict]:
    stmt = (
        select(User, RoomMember.role)
        .join(RoomMember, RoomMember.user_id == User.id)
        .where(RoomMember.room_id == uuid.UUID(room_id))
    )
    result = await db.execute(stmt)
    members = []
    for user, role in result.all():
        members.append({
            "user_id": user.id,
            "nickname": user.nickname,
            "avatar_url": user.avatar_url,
            "role": role.value,
            "status": user.status.value if user.status else "offline",
        })
    return members


async def get_room_messages(db: AsyncSession, room_id: str, limit: int = 50, offset: int = 0) -> list[Message]:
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
    rid = uuid.UUID(room_id)
    uid = uuid.UUID(user_id)

    # Check permission (owner or admin)
    member_result = await db.execute(
        select(RoomMember).where(and_(RoomMember.room_id == rid, RoomMember.user_id == uid))
    )
    member = member_result.scalar_one_or_none()
    if not member or member.role == RoomRole.member:
        raise ValueError("Not authorized")

    room_result = await db.execute(select(Room).where(Room.id == rid))
    room = room_result.scalar_one_or_none()
    if not room:
        raise ValueError("Room not found")

    if name is not None:
        room.name = name
    if description is not None:
        room.description = description

    await db.commit()
    await db.refresh(room)
    return room


async def remove_member(db: AsyncSession, room_id: str, target_user_id: str, actor_id: str):
    rid = uuid.UUID(room_id)
    actor_uid = uuid.UUID(actor_id)
    target_uid = uuid.UUID(target_user_id)

    # Check actor permission
    actor_result = await db.execute(
        select(RoomMember).where(and_(RoomMember.room_id == rid, RoomMember.user_id == actor_uid))
    )
    actor_member = actor_result.scalar_one_or_none()
    if not actor_member or actor_member.role == RoomRole.member:
        raise ValueError("Not authorized")

    # Check target exists
    target_result = await db.execute(
        select(RoomMember).where(and_(RoomMember.room_id == rid, RoomMember.user_id == target_uid))
    )
    target_member = target_result.scalar_one_or_none()
    if not target_member:
        raise ValueError("Member not found")

    # Admin can't remove owner or other admins
    if actor_member.role == RoomRole.admin and target_member.role != RoomRole.member:
        raise ValueError("Not authorized to remove this member")

    await db.delete(target_member)
    await db.commit()
