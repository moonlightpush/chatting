"""
数据模型基类
- 定义所有模型共用的字段（ID、时间戳）
- 类比前端：相当于 TypeScript 的基础 interface，其他类型 extends 它
"""

import uuid                              # UUID 生成器（全局唯一 ID）
from datetime import datetime

from sqlalchemy import DateTime, func    # DateTime = 时间字段类型，func.now() = 数据库当前时间
from sqlalchemy.dialects.postgresql import UUID  # PostgreSQL 的 UUID 类型
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
# DeclarativeBase = SQLAlchemy 的模型基类（所有表模型都继承它）
# Mapped = 类型标注，告诉 IDE 这个字段是什么类型
# mapped_column = 定义一个数据库列（类似前端的字段声明）


class Base(DeclarativeBase):
    """所有模型的顶层基类，SQLAlchemy 用它来追踪所有表定义"""
    pass


class TimestampMixin:
    """
    时间戳混入类
    - 任何继承它的模型都会自动拥有 created_at 字段
    - server_default=func.now() = 由数据库自动填入创建时间
    - 类比前端：相当于 TypeScript 的 { createdAt: Date }
    """
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class UUIDMixin:
    """
    UUID 主键混入类
    - 所有表都用 UUID 作为主键（而非自增数字）
    - 好处：分布式安全、不暴露数据量、前端可以本地生成
    - 类比前端：相当于 { id: string }（用 uuid() 生成的那种）
    """
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
