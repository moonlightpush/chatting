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


from app.modules.auth.router import router as auth_router
from app.modules.friend.router import router as friend_router
from app.modules.ws.router import router as ws_router
from app.modules.chat.router import router as chat_router
from app.modules.room.router import router as room_router

app.include_router(auth_router)
app.include_router(friend_router)
app.include_router(ws_router)
app.include_router(chat_router)
app.include_router(room_router)


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}
