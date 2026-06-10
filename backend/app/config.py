from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://chatx:chatx_dev_password@localhost:5432/chatx"
    redis_url: str = "redis://localhost:6379/0"

    jwt_secret_key: str = "dev-secret-key"
    jwt_access_token_expire_minutes: int = 120
    jwt_refresh_token_expire_days: int = 7

    ai_model_provider: str = "openai"
    ai_model_name: str = "gpt-4o-mini"
    ai_api_key: str = ""
    ai_base_url: str = ""

    class Config:
        env_file = ".env"


settings = Settings()
