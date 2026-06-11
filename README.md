# ChatX — 即时通讯应用

一款面向熟人社交场景的即时通讯应用，支持一对一私聊、群聊、富媒体消息和 AI 机器人。

## 功能特性

### 核心聊天
- 一对一私聊 & 群聊，WebSocket 实时消息收发
- 文字、图片、语音、表情消息
- 消息历史记录，上滑加载更多
- 消息搜索

### 社交
- 邮箱/手机号注册登录
- 好友搜索、申请、接受/拒绝
- 在线状态实时显示（在线/离线/忙碌）

### 群聊管理
- 创建/加入/退出聊天室
- 群主/管理员角色权限
- 移除成员、编辑群信息

### AI 机器人
- 独立 AI 对话页面
- 群聊中 `@AI助手 你的问题` 触发
- 20 轮上下文记忆
- 支持 OpenAI / Claude / 通义千问 / DeepSeek 等模型

### 体验优化
- 未读消息计数
- 浏览器推送通知
- 现代 UI 设计（DM Sans + Outfit 字体，Indigo 主题色）

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | React 18 + TypeScript + Vite + Tailwind CSS + Zustand |
| 后端 | Python 3.11 + FastAPI + SQLAlchemy 2.0 (async) |
| 数据库 | PostgreSQL 15 |
| 缓存/消息 | Redis 7 |
| 实时通信 | WebSocket |
| AI 接入 | LiteLLM（多模型统一接口）|
| 部署 | Docker Compose |

## 快速开始

### 前置要求

- Docker & Docker Compose
- (可选) Node.js 20+, Python 3.11+ 用于本地开发

### 一键启动

```bash
git clone <repo-url> chatting
cd chatting
cp .env.example .env
docker compose up
```

启动完成后：
- 前端：http://localhost:3000
- 后端 API 文档：http://localhost:8000/docs
- 注册账号即可开始使用

### 配置 AI 机器人（可选）

编辑 `.env` 文件：

```env
AI_API_KEY=sk-your-api-key
AI_MODEL_PROVIDER=openai
AI_MODEL_NAME=gpt-4o-mini
AI_BASE_URL=              # 可选，自定义 endpoint
```

未配置时 AI 机器人以回显模式运行。

## 项目结构

```
chatting/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 入口
│   │   ├── config.py            # 配置
│   │   ├── database.py          # 数据库连接
│   │   ├── dependencies.py      # JWT 认证依赖
│   │   ├── models/              # SQLAlchemy 模型
│   │   ├── schemas/             # Pydantic 模型
│   │   └── modules/
│   │       ├── auth/            # 注册/登录/资料
│   │       ├── friend/          # 好友系统
│   │       ├── chat/            # 私聊 + 文件上传
│   │       ├── room/            # 群聊管理
│   │       ├── ws/              # WebSocket
│   │       └── bot/             # AI 机器人
│   ├── tests/                   # 集成测试
│   ├── alembic/                 # 数据库迁移
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── pages/               # 页面组件
│   │   ├── components/          # 通用组件
│   │   ├── stores/              # Zustand 状态
│   │   ├── services/            # API 调用层
│   │   └── types/               # TypeScript 类型
│   └── Dockerfile
├── docker-compose.yml
└── .env.example
```

## 本地开发

### 后端

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 启动依赖服务
docker compose up -d db redis

# 运行
uvicorn app.main:app --reload --port 8000
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

### 测试

```bash
cd backend
docker compose exec db psql -U chatx -c "CREATE DATABASE chatx_test;"
pytest tests/ -v
```

## API 概览

| 模块 | 端点 | 功能 |
|------|------|------|
| Auth | `POST /api/auth/register` | 注册 |
| Auth | `POST /api/auth/login` | 登录 |
| Auth | `GET /api/auth/me` | 当前用户 |
| Auth | `PUT /api/auth/profile` | 更新资料 |
| Friends | `GET /api/friends/search?q=` | 搜索用户 |
| Friends | `POST /api/friends/request` | 发送好友申请 |
| Friends | `GET /api/friends` | 好友列表 |
| Chat | `GET /api/chat/conversations` | 会话列表 |
| Chat | `GET /api/chat/messages/{uid}` | 聊天记录 |
| Chat | `GET /api/chat/search?q=` | 搜索消息 |
| Chat | `POST /api/chat/upload/image` | 上传图片 |
| Chat | `POST /api/chat/upload/voice` | 上传语音 |
| Rooms | `POST /api/rooms` | 创建群聊 |
| Rooms | `POST /api/rooms/{id}/join` | 加入群聊 |
| Rooms | `GET /api/rooms/{id}/members` | 成员列表 |
| Bot | `POST /api/bot/chat` | AI 对话 |
| WebSocket | `ws://host/ws?token=` | 实时消息 |

完整 API 文档访问 http://localhost:8000/docs

## WebSocket 协议

```jsonc
// 客户端 → 服务端
{"type": "private_msg", "to": "user_id", "content": {"type": "text", "text": "hello"}}
{"type": "room_msg", "room_id": "room_id", "content": {"type": "text", "text": "hello"}}
{"type": "typing", "to": "user_id"}

// 服务端 → 客户端
{"type": "new_message", "message": {...}}
{"type": "message_sent", "message": {...}}
{"type": "status_change", "user_id": "xxx", "status": "online"}
{"type": "typing", "from": "user_id"}
```

## License

MIT
