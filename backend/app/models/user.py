"""
用户模型（users 表）
- 存储所有注册用户的基本信息
- 类比前端 TypeScript：
  interface User {
    id: string;
    email?: string;
    phone?: string;
    nickname: string;
    avatar_url?: string;
    signature?: string;
    status: 'online' | 'offline' | 'busy';
    created_at: Date;
  }
"""

import enum  # Python 枚举类型（类似前端的 const enum 或 union type）

from sqlalchemy import String, Enum        # String = 字符串列类型，Enum = 枚举列类型
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, UUIDMixin, TimestampMixin


class UserStatus(str, enum.Enum):
    """用户在线状态枚举（类似前端的 type Status = 'online' | 'offline' | 'busy'）"""
    online = "online"
    offline = "offline"
    busy = "busy"


class User(Base, UUIDMixin, TimestampMixin):
    """
    用户表
    - __tablename__ 指定数据库中的表名
    - 每个 mapped_column 对应表里的一列
    - unique=True 表示这个值不能重复（比如邮箱不能注册两次）
    - nullable=True 表示可以为空（可选字段）
    """
    __tablename__ = "users"

    email: Mapped[str | None] = mapped_column(String, unique=True, nullable=True)       # 邮箱（可选，唯一）
    phone: Mapped[str | None] = mapped_column(String, unique=True, nullable=True)       # 手机号（可选，唯一）
    password_hash: Mapped[str] = mapped_column(String, nullable=False)                  # 加密后的密码（必填）
    nickname: Mapped[str] = mapped_column(String(20), nullable=False)                   # 昵称（必填，最长 20 字）
    avatar_url: Mapped[str | None] = mapped_column(String, nullable=True)               # 头像 URL（可选）
    signature: Mapped[str | None] = mapped_column(String(100), nullable=True)           # 个性签名（可选，最长 100 字）
    status: Mapped[UserStatus] = mapped_column(
        Enum(UserStatus), default=UserStatus.offline                                    # 在线状态，默认离线
    )
