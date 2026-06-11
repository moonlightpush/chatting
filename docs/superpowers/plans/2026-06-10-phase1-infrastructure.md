# Phase 1: Infrastructure Setup — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Set up the complete project skeleton for ChatX — backend (FastAPI), frontend (React), Docker services, database models, and migrations — so that subsequent phases can immediately build features on a working foundation.

**Architecture:** Modular monolith backend with FastAPI, async SQLAlchemy 2.0 for ORM, PostgreSQL for persistence, Redis for caching/pubsub. Frontend is a React 18 + TypeScript SPA built with Vite. All services orchestrated via docker-compose.

**Tech Stack:** Python 3.11+, FastAPI, SQLAlchemy 2.0 (async), Alembic, PostgreSQL 15, Redis 7, React 18, TypeScript, Vite, Zustand, Tailwind CSS, Docker Compose

---

## File Structure

```
chatting/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                # FastAPI app entry point
│   │   ├── config.py              # Pydantic Settings configuration
│   │   ├── database.py            # Async SQLAlchemy engine + session
│   │   ├── dependencies.py        # Shared FastAPI dependencies
│   │   ├── models/
│   │   │   ├── __init__.py        # Import all models for Alembic
│   │   │   ├── base.py            # Declarative base + common mixins
│   │   │   ├── user.py
│   │   │   ├── friend.py
│   │   │   ├── message.py
│   │   │   ├── room.py
│   │   │   └── bot.py
│   │   ├── schemas/
│   │   │   └── __init__.py
│   │   ├── modules/
│   │   │   └── __init__.py
│   │   └── utils/
│   │       └── __init__.py
│   ├── alembic/
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   ├── alembic.ini
│   ├── requirements.txt
│   ├── Dockerfile
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py
│       └── test_health.py
├── frontend/
│   ├── src/
│   │   ├── main.tsx
│   │   ├── App.tsx
│   │   ├── vite-env.d.ts
│   │   ├── index.css
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── stores/
│   │   ├── types/
│   │   └── utils/
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   ├── tsconfig.node.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── .gitignore
```

---

## Task 1: Project Root Files

**Files:**
- Create: `docker-compose.yml`
- Create: `.env.example`
- Create: `.gitignore`

- [ ] **Step 1: Create `.gitignore`**

```gitignore
# Python
__pycache__/
*.py[cod]
*.egg-info/
.venv/
venv/
.env

# Node
node_modules/
dist/

# IDE
.idea/
.vscode/
*.swp

# OS
.DS_Store
Thumbs.db

# Docker
*.log
```

- [ ] **Step 2: Create `.env.example`**

```env
# Database
POSTGRES_USER=chatx
POSTGRES_PASSWORD=chatx_dev_password
POSTGRES_DB=chatx
DATABASE_URL=postgresql+asyncpg://chatx:chatx_dev_password@db:5432/chatx

# Redis
REDIS_URL=redis://redis:6379/0

# JWT
JWT_SECRET_KEY=change-me-in-production-use-a-random-string
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=120
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# AI Bot (V1.1)
AI_MODEL_PROVIDER=openai
AI_MODEL_NAME=gpt-4o-mini
AI_API_KEY=
AI_BASE_URL=
```

- [ ] **Step 3: Create `docker-compose.yml`**

```yaml
services:
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: ${POSTGRES_USER:-chatx}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-chatx_dev_password}
      POSTGRES_DB: ${POSTGRES_DB:-chatx}
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U chatx"]
      interval: 5s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 5s
      retries: 5

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql+asyncpg://chatx:chatx_dev_password@db:5432/chatx
      REDIS_URL: redis://redis:6379/0
      JWT_SECRET_KEY: ${JWT_SECRET_KEY:-dev-secret-key}
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy
    volumes:
      - ./backend:/app
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    volumes:
      - ./frontend:/app
      - /app/node_modules
    command: npm run dev -- --host 0.0.0.0 --port 3000

volumes:
  pgdata:
```

- [ ] **Step 4: Commit**

```bash
git init
git add .gitignore .env.example docker-compose.yml
git commit -m "feat: add project root files (docker-compose, env, gitignore)"
```

---

## Task 2: Backend Skeleton — Configuration & Entry Point

**Files:**
- Create: `backend/requirements.txt`
- Create: `backend/Dockerfile`
- Create: `backend/app/__init__.py`
- Create: `backend/app/config.py`
- Create: `backend/app/main.py`

- [ ] **Step 1: Create `backend/requirements.txt`**

```
fastapi==0.115.6
uvicorn[standard]==0.34.0
sqlalchemy[asyncio]==2.0.36
asyncpg==0.30.0
alembic==1.14.1
redis==5.2.1
pydantic-settings==2.7.1
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.20
httpx==0.28.1
pytest==8.3.4
pytest-asyncio==0.25.0
```

- [ ] **Step 2: Create `backend/Dockerfile`**

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

- [ ] **Step 3: Create `backend/app/__init__.py`**

```python
```

(Empty file — marks the package.)

- [ ] **Step 4: Create `backend/app/config.py`**

```python
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://chatx:chatx_dev_password@localhost:5432/chatx"
    redis_url: str = "redis://localhost:6379/0"

    jwt_secret_key: str = "dev-secret-key"
    jwt_access_token_expire_minutes: int = 120
    jwt_refresh_token_expire_days: int = 7

    ai_model_provider: str = "openai"
    ai_model_name: str = "gpt-4o-mini"
    ai_api_key: str = ""
    ai_base_url: str = ""

    class Config:
        env_file = ".env"


settings = Settings()
```

- [ ] **Step 5: Create `backend/app/main.py`**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="ChatX", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}
```

- [ ] **Step 6: Commit**

```bash
git add backend/requirements.txt backend/Dockerfile backend/app/__init__.py backend/app/config.py backend/app/main.py
git commit -m "feat: add backend skeleton with FastAPI entry point and config"
```

---

## Task 3: Backend Database Setup

**Files:**
- Create: `backend/app/database.py`
- Create: `backend/app/models/__init__.py`
- Create: `backend/app/models/base.py`

- [ ] **Step 1: Create `backend/app/database.py`**

```python
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import settings

engine = create_async_engine(settings.database_url, echo=False)

async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db() -> AsyncSession:
    async with async_session() as session:
        yield session
```

- [ ] **Step 2: Create `backend/app/models/base.py`**

```python
import uuid
from datetime import datetime

from sqlalchemy import DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class UUIDMixin:
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
```

- [ ] **Step 3: Create `backend/app/models/__init__.py`**

```python
from app.models.base import Base
from app.models.user import User
from app.models.friend import Friendship, FriendRequest
from app.models.message import Message
from app.models.room import Room, RoomMember
from app.models.bot import BotConversation

__all__ = [
    "Base",
    "User",
    "Friendship",
    "FriendRequest",
    "Message",
    "Room",
    "RoomMember",
    "BotConversation",
]
```

- [ ] **Step 4: Commit**

```bash
git add backend/app/database.py backend/app/models/
git commit -m "feat: add async database setup and base model mixins"
```

---

## Task 4: Database Models — User & Friend

**Files:**
- Create: `backend/app/models/user.py`
- Create: `backend/app/models/friend.py`

- [ ] **Step 1: Create `backend/app/models/user.py`**

```python
import enum

from sqlalchemy import String, Enum
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, UUIDMixin, TimestampMixin


class UserStatus(str, enum.Enum):
    online = "online"
    offline = "offline"
    busy = "busy"


class User(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "users"

    email: Mapped[str | None] = mapped_column(String, unique=True, nullable=True)
    phone: Mapped[str | None] = mapped_column(String, unique=True, nullable=True)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
    nickname: Mapped[str] = mapped_column(String(20), nullable=False)
    avatar_url: Mapped[str | None] = mapped_column(String, nullable=True)
    signature: Mapped[str | None] = mapped_column(String(100), nullable=True)
    status: Mapped[UserStatus] = mapped_column(
        Enum(UserStatus), default=UserStatus.offline
    )
```

- [ ] **Step 2: Create `backend/app/models/friend.py`**

```python
import enum
import uuid

from sqlalchemy import ForeignKey, Enum, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, UUIDMixin, TimestampMixin


class Friendship(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "friendships"
    __table_args__ = (
        UniqueConstraint("user_id", "friend_id", name="uq_friendship"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    friend_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )


class FriendRequestStatus(str, enum.Enum):
    pending = "pending"
    accepted = "accepted"
    rejected = "rejected"


class FriendRequest(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "friend_requests"

    from_user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    to_user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    status: Mapped[FriendRequestStatus] = mapped_column(
        Enum(FriendRequestStatus), default=FriendRequestStatus.pending
    )
```

- [ ] **Step 3: Commit**

```bash
git add backend/app/models/user.py backend/app/models/friend.py
git commit -m "feat: add User and Friend database models"
```

---

## Task 5: Database Models — Message, Room, Bot

**Files:**
- Create: `backend/app/models/message.py`
- Create: `backend/app/models/room.py`
- Create: `backend/app/models/bot.py`

- [ ] **Step 1: Create `backend/app/models/message.py`**

```python
import enum
import uuid

from sqlalchemy import ForeignKey, Enum, Text, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, UUIDMixin, TimestampMixin


class MessageType(str, enum.Enum):
    text = "text"
    image = "image"
    emoji = "emoji"
    voice = "voice"


class MessageStatus(str, enum.Enum):
    sent = "sent"
    failed = "failed"


class Message(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "messages"
    __table_args__ = (
        Index("ix_messages_sender_created", "sender_id", "created_at"),
        Index("ix_messages_receiver_created", "receiver_id", "created_at"),
        Index("ix_messages_room_created", "room_id", "created_at"),
    )

    sender_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    receiver_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    room_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("rooms.id"), nullable=True
    )
    type: Mapped[MessageType] = mapped_column(Enum(MessageType), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[MessageStatus] = mapped_column(
        Enum(MessageStatus), default=MessageStatus.sent
    )
```

- [ ] **Step 2: Create `backend/app/models/room.py`**

```python
import enum
import uuid

from sqlalchemy import ForeignKey, String, Enum, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, UUIDMixin, TimestampMixin


class Room(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "rooms"

    name: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str | None] = mapped_column(String(200), nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(String, nullable=True)
    owner_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )


class RoomRole(str, enum.Enum):
    owner = "owner"
    admin = "admin"
    member = "member"


class RoomMember(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "room_members"
    __table_args__ = (
        UniqueConstraint("room_id", "user_id", name="uq_room_member"),
    )

    room_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("rooms.id"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    role: Mapped[RoomRole] = mapped_column(
        Enum(RoomRole), default=RoomRole.member
    )
```

- [ ] **Step 3: Create `backend/app/models/bot.py`**

```python
import enum
import uuid

from sqlalchemy import ForeignKey, Enum, Text, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, UUIDMixin, TimestampMixin


class BotRole(str, enum.Enum):
    user = "user"
    assistant = "assistant"


class BotConversation(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "bot_conversations"
    __table_args__ = (
        Index("ix_bot_conversations_user_created", "user_id", "created_at"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    role: Mapped[BotRole] = mapped_column(Enum(BotRole), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    room_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("rooms.id"), nullable=True
    )
```

- [ ] **Step 4: Commit**

```bash
git add backend/app/models/message.py backend/app/models/room.py backend/app/models/bot.py
git commit -m "feat: add Message, Room, and Bot database models"
```

---

## Task 6: Alembic Migration Setup

**Files:**
- Create: `backend/alembic.ini`
- Create: `backend/alembic/env.py`
- Create: `backend/alembic/script.py.mako`
- Create: `backend/alembic/versions/` (directory)

- [ ] **Step 1: Create `backend/alembic.ini`**

```ini
[alembic]
script_location = alembic
prepend_sys_path = .

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
datefmt = %H:%M:%S
```

- [ ] **Step 2: Create `backend/alembic/env.py`**

```python
import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import create_async_engine

from app.config import settings
from app.models import Base

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    context.configure(
        url=settings.database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    connectable = create_async_engine(settings.database_url, poolclass=pool.NullPool)
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

- [ ] **Step 3: Create `backend/alembic/script.py.mako`**

```mako
"""${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

# revision identifiers, used by Alembic.
revision: str = ${repr(up_revision)}
down_revision: Union[str, None] = ${repr(down_revision)}
branch_labels: Union[str, Sequence[str], None] = ${repr(branch_labels)}
depends_on: Union[str, Sequence[str], None] = ${repr(depends_on)}


def upgrade() -> None:
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    ${downgrades if downgrades else "pass"}
```

- [ ] **Step 4: Create empty versions directory**

```bash
mkdir -p backend/alembic/versions
touch backend/alembic/versions/.gitkeep
```

- [ ] **Step 5: Commit**

```bash
git add backend/alembic.ini backend/alembic/
git commit -m "feat: add Alembic migration configuration"
```

---

## Task 7: Backend Test Infrastructure & Health Check Test

**Files:**
- Create: `backend/tests/__init__.py`
- Create: `backend/tests/conftest.py`
- Create: `backend/tests/test_health.py`

- [ ] **Step 1: Create `backend/tests/__init__.py`**

```python
```

(Empty file.)

- [ ] **Step 2: Create `backend/tests/conftest.py`**

```python
import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
```

- [ ] **Step 3: Write the failing test — `backend/tests/test_health.py`**

```python
import pytest


@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

- [ ] **Step 4: Run test to verify it passes**

Run from `backend/` directory:
```bash
cd backend && pip install -r requirements.txt && pytest tests/test_health.py -v
```

Expected: PASS — the health endpoint already exists in `main.py`.

- [ ] **Step 5: Commit**

```bash
git add backend/tests/
git commit -m "feat: add test infrastructure and health check test"
```

---

## Task 8: Backend Module Stubs & Dependencies

**Files:**
- Create: `backend/app/dependencies.py`
- Create: `backend/app/schemas/__init__.py`
- Create: `backend/app/modules/__init__.py`
- Create: `backend/app/utils/__init__.py`

- [ ] **Step 1: Create `backend/app/dependencies.py`**

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db

security = HTTPBearer()


async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> str:
    token = credentials.credentials
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=["HS256"])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
            )
        return user_id
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        )
```

- [ ] **Step 2: Create empty package stubs**

`backend/app/schemas/__init__.py`:
```python
```

`backend/app/modules/__init__.py`:
```python
```

`backend/app/utils/__init__.py`:
```python
```

- [ ] **Step 3: Commit**

```bash
git add backend/app/dependencies.py backend/app/schemas/__init__.py backend/app/modules/__init__.py backend/app/utils/__init__.py
git commit -m "feat: add dependencies (JWT auth) and empty module stubs"
```

---

## Task 9: Frontend Skeleton — Vite + React + TypeScript + Tailwind

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/index.html`
- Create: `frontend/vite.config.ts`
- Create: `frontend/tsconfig.json`
- Create: `frontend/tsconfig.node.json`
- Create: `frontend/tailwind.config.js`
- Create: `frontend/postcss.config.js`
- Create: `frontend/src/main.tsx`
- Create: `frontend/src/App.tsx`
- Create: `frontend/src/index.css`
- Create: `frontend/src/vite-env.d.ts`
- Create: `frontend/Dockerfile`

- [ ] **Step 1: Create `frontend/package.json`**

```json
{
  "name": "chatx-frontend",
  "private": true,
  "version": "0.0.1",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "react-router-dom": "^6.28.0",
    "zustand": "^5.0.2",
    "axios": "^1.7.9"
  },
  "devDependencies": {
    "@types/react": "^18.3.12",
    "@types/react-dom": "^18.3.1",
    "@vitejs/plugin-react": "^4.3.4",
    "autoprefixer": "^10.4.20",
    "postcss": "^8.4.49",
    "tailwindcss": "^3.4.16",
    "typescript": "^5.7.2",
    "vite": "^6.0.3"
  }
}
```

- [ ] **Step 2: Create `frontend/index.html`**

```html
<!DOCTYPE html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>ChatX</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

- [ ] **Step 3: Create `frontend/vite.config.ts`**

```typescript
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
      "/ws": {
        target: "ws://localhost:8000",
        ws: true,
      },
    },
  },
});
```

- [ ] **Step 4: Create `frontend/tsconfig.json`**

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "isolatedModules": true,
    "moduleDetection": "force",
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true,
    "forceConsistentCasingInFileNames": true
  },
  "include": ["src"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
```

- [ ] **Step 5: Create `frontend/tsconfig.node.json`**

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "lib": ["ES2023"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "isolatedModules": true,
    "moduleDetection": "force",
    "noEmit": true,
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true,
    "forceConsistentCasingInFileNames": true
  },
  "include": ["vite.config.ts"]
}
```

- [ ] **Step 6: Create `frontend/tailwind.config.js`**

```javascript
/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {},
  },
  plugins: [],
};
```

- [ ] **Step 7: Create `frontend/postcss.config.js`**

```javascript
export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
};
```

- [ ] **Step 8: Create `frontend/src/vite-env.d.ts`**

```typescript
/// <reference types="vite/client" />
```

- [ ] **Step 9: Create `frontend/src/index.css`**

```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

- [ ] **Step 10: Create `frontend/src/main.tsx`**

```tsx
import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
import "./index.css";

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
```

- [ ] **Step 11: Create `frontend/src/App.tsx`**

```tsx
function App() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-100">
      <h1 className="text-3xl font-bold text-gray-800">ChatX</h1>
    </div>
  );
}

export default App;
```

- [ ] **Step 12: Create `frontend/Dockerfile`**

```dockerfile
FROM node:20-alpine

WORKDIR /app

COPY package.json package-lock.json* ./
RUN npm install

COPY . .

CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "3000"]
```

- [ ] **Step 13: Create frontend directory stubs**

```bash
mkdir -p frontend/src/components frontend/src/pages frontend/src/hooks frontend/src/services frontend/src/stores frontend/src/types frontend/src/utils
touch frontend/src/components/.gitkeep frontend/src/pages/.gitkeep frontend/src/hooks/.gitkeep frontend/src/services/.gitkeep frontend/src/stores/.gitkeep frontend/src/types/.gitkeep frontend/src/utils/.gitkeep
```

- [ ] **Step 14: Commit**

```bash
git add frontend/
git commit -m "feat: add frontend skeleton (Vite + React + TypeScript + Tailwind)"
```

---

## Task 10: Generate Initial Migration & Verify

- [ ] **Step 1: Copy `.env.example` to `.env`**

```bash
cp .env.example .env
```

- [ ] **Step 2: Start database service**

```bash
docker compose up -d db
```

Wait for healthy status:
```bash
docker compose ps
```

Expected: `db` shows `healthy`.

- [ ] **Step 3: Generate initial Alembic migration**

Run from `backend/` directory with `DATABASE_URL` pointing to local docker PostgreSQL:

```bash
cd backend
DATABASE_URL=postgresql+asyncpg://chatx:chatx_dev_password@localhost:5432/chatx alembic revision --autogenerate -m "initial tables"
```

Expected: A new file appears in `backend/alembic/versions/` with all table definitions.

- [ ] **Step 4: Apply the migration**

```bash
DATABASE_URL=postgresql+asyncpg://chatx:chatx_dev_password@localhost:5432/chatx alembic upgrade head
```

Expected: Output shows `Running upgrade -> <revision>, initial tables`

- [ ] **Step 5: Verify tables exist**

```bash
docker compose exec db psql -U chatx -d chatx -c "\dt"
```

Expected: Lists tables `users`, `friendships`, `friend_requests`, `messages`, `rooms`, `room_members`, `bot_conversations`, `alembic_version`.

- [ ] **Step 6: Commit the generated migration**

```bash
git add backend/alembic/versions/
git commit -m "feat: add initial database migration"
```

---

## Task 11: Full Stack Smoke Test

- [ ] **Step 1: Start all services**

```bash
docker compose up -d
```

- [ ] **Step 2: Verify backend health**

```bash
curl http://localhost:8000/api/health
```

Expected: `{"status":"ok"}`

- [ ] **Step 3: Verify frontend loads**

Open `http://localhost:3000` in a browser. Expected: see "ChatX" heading centered on a gray background.

- [ ] **Step 4: Verify API docs**

Open `http://localhost:8000/docs` in a browser. Expected: Swagger UI showing the `/api/health` endpoint.

- [ ] **Step 5: Stop services**

```bash
docker compose down
```

- [ ] **Step 6: Final commit (if any cleanup needed)**

If no changes needed, skip this step. Phase 1 is complete.

---

## Summary

After completing all 11 tasks, you will have:
- A fully working Docker Compose stack (PostgreSQL, Redis, backend, frontend)
- FastAPI backend with async database connection, all models, and Alembic migrations
- React frontend with Vite, TypeScript, Tailwind CSS configured
- Health check endpoint with passing test
- JWT auth dependency ready for Phase 2
- All services verified to work together
