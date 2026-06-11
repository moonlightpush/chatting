import os
import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status

from app.dependencies import get_current_user_id

router = APIRouter(prefix="/api/chat", tags=["chat"])

UPLOAD_DIR = "uploads/chat"

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
ALLOWED_VOICE_TYPES = {"audio/webm", "audio/ogg", "audio/mp4", "audio/mpeg"}


@router.post("/upload/image")
async def upload_image(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user_id),
):
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid image format")
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File too large (max 10MB)")

    os.makedirs(f"{UPLOAD_DIR}/images", exist_ok=True)
    ext = file.filename.split(".")[-1] if file.filename else "png"
    filename = f"{uuid.uuid4()}.{ext}"
    filepath = f"{UPLOAD_DIR}/images/{filename}"
    with open(filepath, "wb") as f:
        f.write(content)
    return {"url": f"/uploads/chat/images/{filename}"}


@router.post("/upload/voice")
async def upload_voice(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user_id),
):
    if file.content_type not in ALLOWED_VOICE_TYPES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid audio format")
    content = await file.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File too large (max 5MB)")

    os.makedirs(f"{UPLOAD_DIR}/voice", exist_ok=True)
    ext = file.filename.split(".")[-1] if file.filename else "webm"
    filename = f"{uuid.uuid4()}.{ext}"
    filepath = f"{UPLOAD_DIR}/voice/{filename}"
    with open(filepath, "wb") as f:
        f.write(content)
    return {"url": f"/uploads/chat/voice/{filename}"}
