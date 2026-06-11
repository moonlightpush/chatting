"""
认证服务层（业务逻辑）
- 处理注册、登录、密码加密、JWT 签发、用户资料更新
- 类比前端：相当于 services/auth.ts 里的各个函数，但包含业务规则
"""

import uuid
from datetime import datetime, timedelta, timezone

from jose import jwt
# jose.jwt = JWT 的编码/解码库
# jwt.encode = 把数据加密成 token 字符串
# 类比前端：相当于后端版的 jsonwebtoken 库

from passlib.context import CryptContext
# passlib = 密码加密库
# CryptContext = 加密上下文，支持多种加密算法
# 类比前端：类似 bcrypt.js，把明文密码变成不可逆的哈希值

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.user import User

# 创建密码加密器，使用 bcrypt 算法（目前最安全的密码哈希算法之一）
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """把明文密码加密成哈希值（不可逆，"123456" → "$2b$12$xxxxx..."）"""
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    """验证明文密码是否和哈希值匹配（登录时用）"""
    return pwd_context.verify(plain, hashed)


def create_access_token(user_id: str) -> str:
    """
    创建访问令牌（短期有效：2 小时）
    - payload 里放 user_id（sub）和过期时间（exp）
    - 前端拿到后存在内存/localStorage，每次请求带上
    """
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_access_token_expire_minutes)
    payload = {"sub": user_id, "exp": expire, "type": "access"}
    return jwt.encode(payload, settings.jwt_secret_key, algorithm="HS256")


def create_refresh_token(user_id: str) -> str:
    """
    创建刷新令牌（长期有效：7 天）
    - access_token 过期后，前端用 refresh_token 换一个新的 access_token
    - 这样用户不用频繁重新登录
    """
    expire = datetime.now(timezone.utc) + timedelta(days=settings.jwt_refresh_token_expire_days)
    payload = {"sub": user_id, "exp": expire, "type": "refresh"}
    return jwt.encode(payload, settings.jwt_secret_key, algorithm="HS256")


async def register_user(
    db: AsyncSession, email: str | None, phone: str | None, password: str, nickname: str
) -> User:
    """
    注册新用户
    1. 验证必须提供邮箱或手机号（至少一个）
    2. 检查邮箱/手机号是否已注册（唯一性校验）
    3. 密码加密后存入数据库
    4. 返回新建的用户对象
    """
    if not email and not phone:
        raise ValueError("Email or phone is required")

    # 检查邮箱是否已存在
    if email:
        existing = await db.execute(select(User).where(User.email == email))
        if existing.scalar_one_or_none():
            raise ValueError("Email already registered")

    # 检查手机号是否已存在
    if phone:
        existing = await db.execute(select(User).where(User.phone == phone))
        if existing.scalar_one_or_none():
            raise ValueError("Phone already registered")

    # 创建用户（密码存的是哈希值，不是明文）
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
    """
    登录验证
    1. 用邮箱或手机号查找用户
    2. 验证密码是否正确
    3. 返回用户对象（成功）或 None（失败）
    """
    stmt = select(User).where((User.email == account) | (User.phone == account))
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    if not user or not verify_password(password, user.password_hash):
        return None
    return user


async def get_user_by_id(db: AsyncSession, user_id: str) -> User | None:
    """根据 ID 查找用户（用于 /me 接口等）"""
    result = await db.execute(select(User).where(User.id == uuid.UUID(user_id)))
    return result.scalar_one_or_none()


async def update_user_profile(
    db: AsyncSession, user_id: str, nickname: str | None = None, signature: str | None = None
) -> User:
    """更新用户资料（昵称、签名）"""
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
    """更新用户头像 URL"""
    user = await get_user_by_id(db, user_id)
    if not user:
        raise ValueError("User not found")
    user.avatar_url = avatar_url
    await db.commit()
    await db.refresh(user)
    return user
