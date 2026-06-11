"""
用户相关的数据格式定义（Pydantic Schema）
- 定义 API 请求体和响应体的数据结构
- 类比前端 TypeScript：就是 interface / type 定义
- Pydantic 会自动做数据验证（类型检查 + 约束校验）

Schema vs Model 的区别：
- Model（models/user.py）= 数据库表结构（对应数据库里怎么存）
- Schema（这个文件）= API 接口格式（对应前端怎么传/收）
- 不一定一一对应，比如 password_hash 不会出现在响应里
"""

import uuid

from pydantic import BaseModel, Field
# BaseModel = Pydantic 的基类（类似前端的 zod.object() 或 yup.object()）
# Field = 字段约束定义（最小长度、最大长度等）


class UserRegisterRequest(BaseModel):
    """注册请求体 — 前端 POST /api/auth/register 时发送的数据格式"""
    email: str | None = None                              # 邮箱（可选）
    phone: str | None = None                              # 手机号（可选）
    password: str = Field(min_length=8, max_length=128)   # 密码（8-128 位）
    nickname: str = Field(min_length=2, max_length=20)    # 昵称（2-20 字）


class UserLoginRequest(BaseModel):
    """登录请求体"""
    account: str    # 邮箱或手机号
    password: str   # 密码


class TokenResponse(BaseModel):
    """登录/注册成功的响应 — 前端拿到后存 token"""
    access_token: str           # 访问令牌（2 小时有效）
    refresh_token: str          # 刷新令牌（7 天有效）
    token_type: str = "bearer"  # 固定为 "bearer"


class UserResponse(BaseModel):
    """用户信息响应 — 前端展示用户资料用"""
    id: uuid.UUID
    email: str | None = None
    phone: str | None = None
    nickname: str
    avatar_url: str | None = None
    signature: str | None = None
    status: str  # "online" / "offline" / "busy"

    model_config = {"from_attributes": True}
    # from_attributes=True 允许从 SQLAlchemy Model 对象直接转成这个格式
    # 类比前端：相当于 JSON.parse(JSON.stringify(dbObject)) 的自动版


class UserUpdateRequest(BaseModel):
    """更新资料请求体"""
    nickname: str | None = Field(None, min_length=2, max_length=20)   # 可选更新昵称
    signature: str | None = Field(None, max_length=100)               # 可选更新签名
