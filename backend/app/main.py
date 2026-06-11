"""
FastAPI 应用入口
- 创建 app 实例，配置中间件，注册所有路由
- 类比前端：相当于 main.tsx 里的 <App> 组件 + React Router 配置
"""

import asyncio                           # Python 异步编程库（类似前端的 Promise/async-await 底层）
from contextlib import asynccontextmanager  # 异步上下文管理器（管理启动/关闭生命周期）

from fastapi import FastAPI              # Web 框架（类似前端的 Express/Koa，但自带类型验证）
from fastapi.middleware.cors import CORSMiddleware
# CORS 中间件：允许前端跨域请求后端 API
# 类比前端：就是解决 "Access-Control-Allow-Origin" 错误的东西

from app.database import engine
from app.models.base import Base
import app.models  # noqa: F401 — 确保所有 model 被导入注册到 Base.metadata（否则建表时会漏）


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理（启动时执行）
    - 连接数据库并自动创建所有表（如果不存在的话）
    - 有重试机制：最多尝试 10 次，每次间隔 2 秒
    - 类比前端：相当于 useEffect(() => { initDB() }, []) 在 App 挂载时执行
    """
    for attempt in range(10):
        try:
            async with engine.begin() as conn:
                # run_sync 把同步的 create_all 放到异步环境中执行
                # create_all = 根据所有 Model 定义自动建表（已存在的表不会重建）
                await conn.run_sync(Base.metadata.create_all)
            break
        except Exception:
            if attempt == 9:
                raise  # 10 次都失败就崩溃退出
            await asyncio.sleep(2)  # 等 2 秒后重试（数据库可能还没启动好）
    yield  # 应用运行中... 直到关闭


# 创建 FastAPI 应用实例
app = FastAPI(title="ChatX", version="1.0.0", lifespan=lifespan)

# 配置 CORS（跨域资源共享）
# 类比前端：告诉浏览器 "localhost:3000 的前端可以访问这个后端 API"
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # 允许的前端地址
    allow_credentials=True,                   # 允许携带 cookie
    allow_methods=["*"],                      # 允许所有 HTTP 方法（GET/POST/PUT/DELETE）
    allow_headers=["*"],                      # 允许所有请求头
)


# ====== 注册所有路由模块 ======
# 类比前端：相当于 React Router 里注册各个页面路由
from app.modules.auth.router import router as auth_router      # 认证：注册/登录
from app.modules.friend.router import router as friend_router  # 好友系统
from app.modules.ws.router import router as ws_router          # WebSocket 实时通信
from app.modules.chat.router import router as chat_router      # 聊天消息
from app.modules.chat.upload import router as upload_router    # 文件上传（图片/语音）
from app.modules.room.router import router as room_router      # 群聊管理
from app.modules.bot.router import router as bot_router        # AI 机器人

app.include_router(auth_router)
app.include_router(friend_router)
app.include_router(ws_router)
app.include_router(chat_router)
app.include_router(upload_router)
app.include_router(room_router)
app.include_router(bot_router)


@app.get("/api/health")
async def health_check():
    """健康检查接口，用于确认服务是否在线（Docker/k8s 用它判断服务状态）"""
    return {"status": "ok"}


# ====== 静态文件服务 ======
# 把 uploads/ 目录暴露为可访问的 URL，用于图片和语音文件
# 类比前端：相当于 Vite 的 public 目录，文件可以通过 URL 直接访问
from fastapi.staticfiles import StaticFiles
import os

os.makedirs("uploads", exist_ok=True)  # 确保 uploads 目录存在
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
