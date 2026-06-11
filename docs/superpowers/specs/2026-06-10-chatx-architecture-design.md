# ChatX 技术架构设计文档

## 1. 概述

### 1.1 目的

为 ChatX 即时通讯应用提供完整的技术架构设计，指导后续开发实施。

### 1.2 技术决策摘要

| 决策项 | 选择 | 理由 |
|--------|------|------|
| 架构模式 | 模块化单体 | 部署简单、代码组织清晰、适合小规模 |
| 后端语言 | Python 3.11+ | 用户熟悉、生态丰富 |
| 后端框架 | FastAPI | 异步性能好、WebSocket 原生支持、自动生成 API 文档 |
| 前端框架 | React 18+ (TypeScript) | 生态最大、组件库丰富 |
| 数据库 | PostgreSQL 15+ | 关系型、事务支持、JSON 字段灵活 |
| 缓存/消息 | Redis 7+ | 在线状态、Pub/Sub、Bot 上下文缓存 |
| 实时通信 | WebSocket | 低延迟、双向通信 |
| 文件存储 | 本地存储（可切换 S3） | MVP 阶段简单，后续可扩展 |
| ORM | SQLAlchemy 2.0 (async) | Python 生态标准、异步支持 |
| AI 接入 | LiteLLM | 统一接口对接多模型厂商 |

### 1.3 用户规模

< 1000 用户，单服务器部署。

---

## 2. 系统架构

### 2.1 整体拓扑

```
┌─────────────────────────────────────────────────────────┐
│                   React SPA (Vite)                       │
│  登录注册 │ 好友列表 │ 会话列表 │ 聊天页 │ 个人资料     │
└─────────────────┬─────────────────┬─────────────────────┘
                  │ HTTP/REST       │ WebSocket
                  ▼                 ▼
┌─────────────────────────────────────────────────────────┐
│              FastAPI Application (模块化单体)             │
│                                                           │
│  ┌──────┐ ┌────────┐ ┌──────┐ ┌──────┐ ┌─────┐        │
│  │ Auth │ │ Friend │ │ Chat │ │ Room │ │ Bot │        │
│  └──────┘ └────────┘ └──────┘ └──────┘ └─────┘        │
│                                                           │
│  ┌──────────────────────────────────────────────┐       │
│  │              WebSocket Manager                │       │
│  └──────────────────────────────────────────────┘       │
└───────────────┬───────────────────────┬─────────────────┘
                │                       │
                ▼                       ▼
┌───────────────────┐      ┌────────────────────────┐
│   PostgreSQL      │      │        Redis           │
└───────────────────┘      └────────────────────────┘
```

### 2.2 项目目录结构

```
chatting/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 入口
│   │   ├── config.py            # 配置管理
│   │   ├── database.py          # 数据库连接
│   │   ├── dependencies.py      # 公共依赖（认证等）
│   │   ├── models/              # SQLAlchemy 模型
│   │   │   ├── user.py
│   │   │   ├── friend.py
│   │   │   ├── message.py
│   │   │   ├── room.py
│   │   │   └── bot.py
│   │   ├── schemas/             # Pydantic 请求/响应模型
│   │   │   ├── user.py
│   │   │   ├── friend.py
│   │   │   ├── message.py
│   │   │   ├── room.py
│   │   │   └── bot.py
│   │   ├── modules/             # 业务模块
│   │   │   ├── auth/
│   │   │   │   ├── router.py
│   │   │   │   └── service.py
│   │   │   ├── friend/
│   │   │   │   ├── router.py
│   │   │   │   └── service.py
│   │   │   ├── chat/
│   │   │   │   ├── router.py
│   │   │   │   └── service.py
│   │   │   ├── room/
│   │   │   │   ├── router.py
│   │   │   │   └── service.py
│   │   │   ├── bot/
│   │   │   │   ├── router.py
│   │   │   │   ├── service.py
│   │   │   │   └── providers.py  # 第三方模型适配
│   │   │   └── ws/
│   │   │       ├── router.py
│   │   │       └── manager.py
│   │   └── utils/               # 工具函数
│   ├── alembic/                 # 数据库迁移
│   ├── tests/
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/          # 通用组件
│   │   ├── pages/               # 页面
│   │   ├── hooks/               # 自定义 hooks
│   │   ├── services/            # API 调用层
│   │   ├── stores/              # 状态管理 (Zustand)
│   │   ├── types/               # TypeScript 类型
│   │   └── utils/
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml           # 一键启动所有服务
└── docs/
```

---

## 3. 模块详细设计

### 3.1 Auth 模块

**职责：** 用户注册、登录、JWT 鉴权、个人资料管理

**API 端点：**

| 方法 | 路径 | 功能 |
|------|------|------|
| POST | /api/auth/register | 注册 |
| POST | /api/auth/login | 登录，返回 JWT |
| GET | /api/auth/me | 获取当前用户信息 |
| PUT | /api/auth/profile | 更新个人资料 |
| POST | /api/auth/avatar | 上传头像 |

**认证流程：**
1. 用户提交手机号/邮箱 + 密码注册
2. 密码经 bcrypt 加密存储
3. 登录成功返回 access_token（JWT，2h 过期）+ refresh_token（7d）
4. 后续请求在 Header 中携带 `Authorization: Bearer <token>`

### 3.2 Friend 模块

**职责：** 搜索用户、好友申请/接受/拒绝、好友列表

**API 端点：**

| 方法 | 路径 | 功能 |
|------|------|------|
| GET | /api/friends | 获取好友列表 |
| GET | /api/friends/search?q=xxx | 搜索用户 |
| POST | /api/friends/request | 发送好友申请 |
| GET | /api/friends/requests | 获取收到的好友申请 |
| PUT | /api/friends/request/{id}/accept | 接受申请 |
| PUT | /api/friends/request/{id}/reject | 拒绝申请 |

**实时通知：** 收到好友申请时，通过 WebSocket 推送通知给目标用户。

### 3.3 Chat 模块

**职责：** 一对一私聊消息收发、历史记录查询

**API 端点：**

| 方法 | 路径 | 功能 |
|------|------|------|
| GET | /api/chat/conversations | 获取会话列表 |
| GET | /api/chat/messages/{user_id} | 获取与某人的聊天记录（分页） |
| POST | /api/chat/messages | 发送消息（HTTP 备用通道） |

**消息收发主流程（WebSocket）：**
1. 客户端通过 WebSocket 发送消息 `{type: "private_msg", to: user_id, content: {...}}`
2. 服务端存储消息到 PostgreSQL
3. 通过 Redis Pub/Sub 找到目标用户的 WebSocket 连接
4. 实时推送给接收方
5. 接收方不在线时，下次登录拉取未读消息

**消息格式：**
```json
{
  "id": "uuid",
  "type": "text|image|emoji|voice",
  "content": "文本内容 或 文件URL",
  "sender_id": "uuid",
  "receiver_id": "uuid",
  "status": "sending|sent|failed",
  "created_at": "2026-06-10T12:00:00Z"
}
```

### 3.4 Room 模块

**职责：** 聊天室创建/加入/退出、群消息广播、成员管理

**API 端点：**

| 方法 | 路径 | 功能 |
|------|------|------|
| POST | /api/rooms | 创建聊天室 |
| GET | /api/rooms | 获取已加入的聊天室列表 |
| GET | /api/rooms/search?q=xxx | 搜索聊天室 |
| POST | /api/rooms/{id}/join | 加入聊天室 |
| POST | /api/rooms/{id}/leave | 退出聊天室 |
| GET | /api/rooms/{id}/members | 获取成员列表 |
| GET | /api/rooms/{id}/messages | 获取群消息历史（分页） |
| PUT | /api/rooms/{id} | 修改群信息（群主/管理员） |
| DELETE | /api/rooms/{id}/members/{uid} | 移除成员（群主/管理员） |

**群消息广播流程：**
1. 成员通过 WebSocket 发送 `{type: "room_msg", room_id: xxx, content: {...}}`
2. 服务端存储消息
3. 通过 Redis Pub/Sub 广播给该群所有在线成员

**角色权限：**
- 群主（owner）：全部权限
- 管理员（admin）：移除普通成员、修改群公告
- 普通成员（member）：发消息、查看成员列表

### 3.5 Bot 模块

**职责：** AI 机器人消息识别、多轮对话管理、第三方模型调用

**触发方式：**
- 群聊中 `@AI助手 <问题>` → 机器人在群里回复
- 私聊中直接给机器人发消息 → 机器人私聊回复

**多轮对话：**
- 每个用户与 Bot 的对话维护独立上下文
- 上下文存储在 Redis（最近 20 条消息），持久化到 PostgreSQL
- 上下文窗口：保留最近 20 轮对话作为 prompt context

**第三方模型接入（通过 LiteLLM）：**
```python
# 配置示例（后端 .env）
AI_MODEL_PROVIDER=openai     # openai / anthropic / zhipu / deepseek
AI_MODEL_NAME=gpt-4o-mini
AI_API_KEY=sk-xxx
AI_BASE_URL=                  # 可选，自定义 endpoint
```

**流式响应：**
- Bot 回复通过 WebSocket 流式推送（逐 token）
- 客户端实时渲染打字效果

### 3.6 WebSocket 模块

**职责：** 连接生命周期管理、消息路由、在线状态、实时推送

**连接管理：**
- 客户端登录后建立 WebSocket 连接，携带 JWT 认证
- 服务端维护 `{user_id: websocket_connection}` 映射（Redis）
- 心跳机制：30s ping/pong，超时断开

**消息路由协议：**
```json
// 客户端 → 服务端
{"type": "private_msg", "to": "user_id", "content": {...}}
{"type": "room_msg", "room_id": "room_id", "content": {...}}
{"type": "typing", "to": "user_id"}

// 服务端 → 客户端
{"type": "new_message", "message": {...}}
{"type": "friend_request", "from": {...}}
{"type": "status_change", "user_id": "xxx", "status": "online|offline|busy"}
{"type": "bot_reply", "content": "...", "done": false}
```

**在线状态：**
- 连接建立 → 设置 Redis `online:{user_id} = "online"`
- 连接断开 → 删除 key，广播离线状态给好友
- 用户手动设置忙碌 → 更新 Redis value

---

## 4. 数据模型

### 4.1 核心表结构

```sql
-- 用户表
users (
  id UUID PK,
  email VARCHAR UNIQUE,
  phone VARCHAR UNIQUE,
  password_hash VARCHAR NOT NULL,
  nickname VARCHAR(20) NOT NULL,
  avatar_url VARCHAR,
  signature VARCHAR(100),
  status ENUM('online', 'offline', 'busy') DEFAULT 'offline',
  created_at TIMESTAMP
)

-- 好友关系表
friendships (
  id UUID PK,
  user_id UUID FK → users,
  friend_id UUID FK → users,
  created_at TIMESTAMP,
  UNIQUE(user_id, friend_id)
)

-- 好友申请表
friend_requests (
  id UUID PK,
  from_user_id UUID FK → users,
  to_user_id UUID FK → users,
  status ENUM('pending', 'accepted', 'rejected') DEFAULT 'pending',
  created_at TIMESTAMP
)

-- 消息表
messages (
  id UUID PK,
  sender_id UUID FK → users,
  receiver_id UUID FK → users NULL,    -- 私聊对象
  room_id UUID FK → rooms NULL,        -- 群聊ID
  type ENUM('text', 'image', 'emoji', 'voice'),
  content TEXT,                          -- 文本内容或文件URL
  status ENUM('sent', 'failed') DEFAULT 'sent',
  created_at TIMESTAMP,
  INDEX(sender_id, created_at),
  INDEX(receiver_id, created_at),
  INDEX(room_id, created_at)
)

-- 聊天室表
rooms (
  id UUID PK,
  name VARCHAR(50) NOT NULL,
  description VARCHAR(200),
  avatar_url VARCHAR,
  owner_id UUID FK → users,
  created_at TIMESTAMP
)

-- 聊天室成员表
room_members (
  id UUID PK,
  room_id UUID FK → rooms,
  user_id UUID FK → users,
  role ENUM('owner', 'admin', 'member') DEFAULT 'member',
  joined_at TIMESTAMP,
  UNIQUE(room_id, user_id)
)

-- Bot 对话历史表
bot_conversations (
  id UUID PK,
  user_id UUID FK → users,
  role ENUM('user', 'assistant'),
  content TEXT,
  room_id UUID NULL,    -- NULL表示私聊，有值表示群聊触发
  created_at TIMESTAMP,
  INDEX(user_id, created_at)
)
```

---

## 5. 前端架构

### 5.1 技术选型

| 技术 | 用途 |
|------|------|
| React 18 + TypeScript | UI 框架 |
| Vite | 构建工具 |
| React Router v6 | 路由 |
| Zustand | 状态管理（轻量、简单） |
| Tailwind CSS | 样式 |
| Axios | HTTP 请求 |
| 原生 WebSocket | 实时通信 |

### 5.2 页面结构

```
/login          → 登录页
/register       → 注册页
/               → 主页（会话列表）
/chat/:userId   → 私聊页
/room/:roomId   → 群聊页
/friends        → 好友列表 & 搜索
/profile        → 个人资料
/room/:id/info  → 聊天室信息 & 管理
```

### 5.3 状态管理

- **authStore** — 用户登录态、token、个人信息
- **chatStore** — 会话列表、当前聊天消息、未读计数
- **friendStore** — 好友列表、好友申请
- **roomStore** — 聊天室列表、成员
- **wsStore** — WebSocket 连接状态、在线状态

---

## 6. 部署方案

### 6.1 开发环境

```yaml
# docker-compose.yml
services:
  backend:
    build: ./backend
    ports: ["8000:8000"]
    depends_on: [db, redis]

  frontend:
    build: ./frontend
    ports: ["3000:3000"]

  db:
    image: postgres:15
    ports: ["5432:5432"]

  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]
```

### 6.2 生产部署

单台服务器（2C4G 足够 <1000 用户）：
- Nginx 反向代理（前端静态文件 + 后端 API + WebSocket）
- Uvicorn 运行 FastAPI（多 worker）
- PostgreSQL + Redis 同机部署
- systemd 管理进程

---

## 7. 安全设计

- 密码：bcrypt 哈希，salt 12 rounds
- 传输：全链路 HTTPS/WSS
- 认证：JWT access_token(2h) + refresh_token(7d)
- 文件上传：限制类型和大小，文件名随机化
- SQL 注入：SQLAlchemy 参数化查询
- XSS：前端 React 自动转义 + CSP Header
- 频率限制：关键接口（登录、注册、搜索）限流

---

## 8. 开放问题（技术选型后补充）

- 语音消息编码格式（建议 WebM/Opus，浏览器原生支持）
- 文件存储目录结构
- 日志和监控方案
