"""
文件上传路由
- 处理聊天中的图片和语音文件上传
- 保存到本地 uploads/ 目录，返回可访问的 URL
- 类比前端：相当于前端 <input type="file"> 选择文件后调用的上传接口
"""

import os
import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status

from app.dependencies import get_current_user_id

router = APIRouter(prefix="/api/chat", tags=["chat"])

UPLOAD_DIR = "uploads/chat"  # 文件存储根目录

# 允许的文件类型（MIME type）
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
ALLOWED_VOICE_TYPES = {"audio/webm", "audio/ogg", "audio/mp4", "audio/mpeg"}


@router.post("/upload/image")
async def upload_image(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user_id),  # 需要登录才能上传
):
    """
    上传图片 POST /api/chat/upload/image
    - 前端用 FormData 提交
    - 限制：只允许 jpg/png/gif/webp，最大 10MB
    - 返回 {url: "/uploads/chat/images/xxx.png"}
    - 前端拿到 url 后通过 WebSocket 发送图片消息
    """
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid image format")
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:  # 10MB
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File too large (max 10MB)")

    os.makedirs(f"{UPLOAD_DIR}/images", exist_ok=True)
    ext = file.filename.split(".")[-1] if file.filename else "png"
    filename = f"{uuid.uuid4()}.{ext}"  # UUID 重命名防冲突
    filepath = f"{UPLOAD_DIR}/images/{filename}"
    with open(filepath, "wb") as f:
        f.write(content)
    return {"url": f"/uploads/chat/images/{filename}"}


@router.post("/upload/voice")
async def upload_voice(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user_id),
):
    """
    上传语音 POST /api/chat/upload/voice
    - 前端录音后用 FormData 提交 webm/ogg 文件
    - 限制：最大 5MB
    - 返回 {url: "/uploads/chat/voice/xxx.webm"}
    """
    if file.content_type not in ALLOWED_VOICE_TYPES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid audio format")
    content = await file.read()
    if len(content) > 5 * 1024 * 1024:  # 5MB
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File too large (max 5MB)")

    os.makedirs(f"{UPLOAD_DIR}/voice", exist_ok=True)
    ext = file.filename.split(".")[-1] if file.filename else "webm"
    filename = f"{uuid.uuid4()}.{ext}"
    filepath = f"{UPLOAD_DIR}/voice/{filename}"
    with open(filepath, "wb") as f:
        f.write(content)
    return {"url": f"/uploads/chat/voice/{filename}"}
