"""
全局依赖：JWT 认证
- 从请求头的 Authorization: Bearer <token> 中提取并验证用户身份
- 类比前端：相当于 axios 拦截器里检查 token 是否有效
"""

from fastapi import Depends, HTTPException, status
# Depends = FastAPI 的依赖注入（类似前端的 HOC 或 middleware）
# HTTPException = 抛出 HTTP 错误响应（类似前端 throw new Error + 设置 status code）

from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
# HTTPBearer = 自动从请求头提取 Bearer token 的工具

from jose import JWTError, jwt
# jose = JavaScript Object Signing and Encryption 的 Python 实现
# jwt.decode = 解码并验证 JWT token（类似前端的 jwt-decode 库）

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db

# 声明认证方式为 Bearer Token
security = HTTPBearer()


async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> str:
    """
    从请求中提取当前登录用户的 ID

    工作流程：
    1. HTTPBearer 自动从请求头 "Authorization: Bearer xxx" 中取出 token
    2. 用 jwt_secret_key 解密 token，拿到 payload（载荷）
    3. 从 payload 的 "sub"（subject）字段取出 user_id
    4. 如果 token 无效或过期，返回 401 Unauthorized

    类比前端：
    - 相当于 useAuth() hook 返回的 currentUser.id
    - 每个需要登录才能访问的 API 都会调用这个函数
    """
    token = credentials.credentials  # 拿到 token 字符串
    try:
        # 解密 token（HS256 是加密算法，和前端签发时要一致）
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=["HS256"])
        user_id: str = payload.get("sub")  # "sub" 是 JWT 标准字段，存放用户标识
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
            )
        return user_id
    except JWTError:
        # token 过期、被篡改、格式错误等都会走这里
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        )
