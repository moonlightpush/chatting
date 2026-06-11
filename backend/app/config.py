from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # 数据库连接URL，默认使用PostgreSQL数据库
    database_url: str = "postgresql+asyncpg://chatx:chatx_dev_password@localhost:5432/chatx"
    # Redis缓存连接URL，默认连接本地Redis服务
    redis_url: str = "redis://localhost:6379/0"

    # JWT认证相关配置
    # JWT密钥，用于签名令牌，默认为开发环境密钥
    jwt_secret_key: str = "dev-secret-key"
    # JWT访问令牌过期时间（分钟），默认为120分钟（2小时）
    jwt_access_token_expire_minutes: int = 120
    # JWT刷新令牌过期时间（天），默认为7天
    jwt_refresh_token_expire_days: int = 7

    # AI模型相关配置
    # AI模型提供商，默认使用OpenAI
    ai_model_provider: str = "openai"
    # AI模型名称，默认使用gpt-4o-mini模型
    ai_model_name: str = "gpt-4o-mini"
    # AI API密钥，默认为空，需要从环境变量中获取
    ai_api_key: str = ""
    # AI API基础URL，默认为空，可以自定义API端点
    ai_base_url: str = ""

    # 配置类，用于指定从.env文件加载环境变量
    class Config:
        env_file = ".env"


settings = Settings()
