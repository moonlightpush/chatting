import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine
from app.models.base import Base
import app.models  # noqa: F401 — ensure all models registered with Base.metadata


@asynccontextmanager
async def lifespan(app: FastAPI):
    for attempt in range(10):
        try:
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            break
        except Exception:
            if attempt == 9:
                raise
            await asyncio.sleep(2)
    yield


app = FastAPI(title="ChatX", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


from app.modules.auth.router import router as auth_router
from app.modules.friend.router import router as friend_router
from app.modules.ws.router import router as ws_router
from app.modules.chat.router import router as chat_router
from app.modules.chat.upload import router as upload_router
from app.modules.room.router import router as room_router
from app.modules.bot.router import router as bot_router

app.include_router(auth_router)
app.include_router(friend_router)
app.include_router(ws_router)
app.include_router(chat_router)
app.include_router(upload_router)
app.include_router(room_router)
app.include_router(bot_router)


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}


from fastapi.staticfiles import StaticFiles
import os

os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
