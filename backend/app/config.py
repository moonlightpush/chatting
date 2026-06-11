"""
应用配置文件
- 使用 pydantic-settings 管理所有配置项
- 支持从 .env 文件自动加载环境变量
- 类比前端：相当于 .env + import.meta.env 的配置管理
"""

from pydantic_settings import BaseSettings  # Pydantic 的配置管理工具，能自动从环境变量和 .env 文件读取配置


class Settings(BaseSettings):
    # ====== 数据库配置 ======
    # PostgreSQL 连接地址，格式：协议://用户名:密码@主机:端口/数据库名
    # asyncpg = Python 的异步 PostgreSQL 驱动（类比前端：数据库的 fetch 客户端）
    database_url: str = "postgresql+asyncpg://chatx:chatx_dev_password@localhost:5432/chatx"

    # Redis 连接地址，用于缓存在线状态
    redis_url: str = "redis://localhost:6379/0"

    # ====== JWT 认证配置 ======
    # JWT = JSON Web Token，用户登录后服务器签发的"通行证"
    # 类比前端：就是你存在 localStorage 里的 token
    jwt_secret_key: str = "dev-secret-key"                  # 签名密钥（用来加密/验证 token 真伪）
    jwt_access_token_expire_minutes: int = 120              # 访问令牌有效期：2 小时
    jwt_refresh_token_expire_days: int = 7                  # 刷新令牌有效期：7 天

    # ====== AI 模型配置 ======
    ai_model_provider: str = "openai"       # 模型提供商（openai / anthropic / deepseek 等）
    ai_model_name: str = "gpt-4o-mini"      # 具体模型名称
    ai_api_key: str = ""                    # API 密钥（空 = 使用回显模式）
    ai_base_url: str = ""                   # 自定义 API 端点（可选，用于代理或国内镜像）

    class Config:
        env_file = ".env"  # 从项目根目录的 .env 文件加载配置，优先级高于默认值


# 全局单例，整个应用通过 `from app.config import settings` 使用
settings = Settings()
