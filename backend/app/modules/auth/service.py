import uuid
from datetime import datetime, timedelta, timezone

from jose import jwt
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.user import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(user_id: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_access_token_expire_minutes)
    payload = {"sub": user_id, "exp": expire, "type": "access"}
    return jwt.encode(payload, settings.jwt_secret_key, algorithm="HS256")


def create_refresh_token(user_id: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(days=settings.jwt_refresh_token_expire_days)
    payload = {"sub": user_id, "exp": expire, "type": "refresh"}
    return jwt.encode(payload, settings.jwt_secret_key, algorithm="HS256")


async def register_user(
    db: AsyncSession, email: str | None, phone: str | None, password: str, nickname: str
) -> User:
    if not email and not phone:
        raise ValueError("Email or phone is required")

    if email:
        existing = await db.execute(select(User).where(User.email == email))
        if existing.scalar_one_or_none():
            raise ValueError("Email already registered")

    if phone:
        existing = await db.execute(select(User).where(User.phone == phone))
        if existing.scalar_one_or_none():
            raise ValueError("Phone already registered")

    user = User(
        id=uuid.uuid4(),
        email=email,
        phone=phone,
        password_hash=hash_password(password),
        nickname=nickname,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def authenticate_user(db: AsyncSession, account: str, password: str) -> User | None:
    stmt = select(User).where((User.email == account) | (User.phone == account))
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    if not user or not verify_password(password, user.password_hash):
        return None
    return user


async def get_user_by_id(db: AsyncSession, user_id: str) -> User | None:
    result = await db.execute(select(User).where(User.id == uuid.UUID(user_id)))
    return result.scalar_one_or_none()


async def update_user_profile(
    db: AsyncSession, user_id: str, nickname: str | None = None, signature: str | None = None
) -> User:
    user = await get_user_by_id(db, user_id)
    if not user:
        raise ValueError("User not found")
    if nickname is not None:
        user.nickname = nickname
    if signature is not None:
        user.signature = signature
    await db.commit()
    await db.refresh(user)
    return user


async def update_user_avatar(db: AsyncSession, user_id: str, avatar_url: str) -> User:
    user = await get_user_by_id(db, user_id)
    if not user:
        raise ValueError("User not found")
    user.avatar_url = avatar_url
    await db.commit()
    await db.refresh(user)
    return user
