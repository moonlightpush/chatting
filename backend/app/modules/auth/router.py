"""
认证路由（HTTP API 端点）
- 定义 /api/auth/ 下的所有接口
- 类比前端：相当于 Next.js 的 API routes，处理 HTTP 请求并返回 JSON
- router → service 的关系 = 前端的 page → service 的关系
  - router 只做：接收请求、调用 service、返回响应、处理错误
  - service 做实际的业务逻辑
"""

import os
import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
# APIRouter = 路由分组器（类似前端的 Router，把相关接口组织在一起）
# Depends = 依赖注入（自动调用指定函数获取参数，类似 React 的 useContext）
# HTTPException = 返回 HTTP 错误（类似前端 throw + status code）
# UploadFile = 文件上传类型（前端 FormData 里的 file）
# File(...) = 标记参数是必须的文件

from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user_id  # JWT 认证依赖，从 token 中取出 user_id
from app.schemas.user import (
    UserRegisterRequest,   # 注册请求体的数据格式定义
    UserLoginRequest,      # 登录请求体的数据格式定义
    TokenResponse,         # 登录/注册成功返回的 token 格式
    UserResponse,          # 用户信息响应格式
    UserUpdateRequest,     # 更新资料请求体格式
)
from app.modules.auth.service import (
    register_user,
    authenticate_user,
    get_user_by_id,
    update_user_profile,
    update_user_avatar,
    create_access_token,
    create_refresh_token,
)

# 创建路由组，所有接口都以 /api/auth 开头
router = APIRouter(prefix="/api/auth", tags=["auth"])

UPLOAD_DIR = "uploads/avatars"  # 头像文件存储目录


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(req: UserRegisterRequest, db: AsyncSession = Depends(get_db)):
    """
    注册接口 POST /api/auth/register
    - 前端提交 {email?, phone?, password, nickname}
    - 成功返回 {access_token, refresh_token}
    - 类比前端：fetch('/api/auth/register', { method: 'POST', body: formData })
    """
    try:
        user = await register_user(db, req.email, req.phone, req.password, req.nickname)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return TokenResponse(
        access_token=create_access_token(str(user.id)),
        refresh_token=create_refresh_token(str(user.id)),
    )


@router.post("/login", response_model=TokenResponse)
async def login(req: UserLoginRequest, db: AsyncSession = Depends(get_db)):
    """
    登录接口 POST /api/auth/login
    - 前端提交 {account(邮箱或手机), password}
    - 成功返回 token，失败返回 401
    """
    user = await authenticate_user(db, req.account, req.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
        )
    return TokenResponse(
        access_token=create_access_token(str(user.id)),
        refresh_token=create_refresh_token(str(user.id)),
    )


@router.get("/me", response_model=UserResponse)
async def get_me(
    user_id: str = Depends(get_current_user_id),  # 自动从 token 提取当前用户 ID
    db: AsyncSession = Depends(get_db),
):
    """
    获取当前用户信息 GET /api/auth/me
    - 前端带着 Authorization: Bearer xxx 请求
    - 返回当前登录用户的完整信息
    """
    user = await get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.put("/profile", response_model=UserResponse)
async def update_profile(
    req: UserUpdateRequest,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """更新用户资料 PUT /api/auth/profile"""
    try:
        user = await update_user_profile(db, user_id, req.nickname, req.signature)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return user


@router.post("/avatar", response_model=UserResponse)
async def upload_avatar(
    file: UploadFile = File(...),              # 从 FormData 中接收文件
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    上传头像 POST /api/auth/avatar
    - 前端用 FormData 上传图片文件
    - 后端保存到 uploads/avatars/ 目录
    - 返回更新后的用户信息（含新头像 URL）
    """
    # 校验文件类型
    if file.content_type not in ("image/jpeg", "image/png", "image/gif"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid image format"
        )
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    ext = file.filename.split(".")[-1] if file.filename else "png"
    filename = f"{uuid.uuid4()}.{ext}"    # 用 UUID 重命名，避免文件名冲突
    filepath = os.path.join(UPLOAD_DIR, filename)
    content = await file.read()
    # 校验文件大小（最大 10MB）
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="File too large (max 10MB)"
        )
    with open(filepath, "wb") as f:
        f.write(content)
    avatar_url = f"/uploads/avatars/{filename}"
    user = await update_user_avatar(db, user_id, avatar_url)
    return user
