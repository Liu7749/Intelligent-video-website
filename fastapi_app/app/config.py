from functools import lru_cache
import os
from pathlib import Path
from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# 加载 .env 文件 - 查找 fastapi_app 目录下的 .env
current_file = Path(__file__).resolve()
possible_paths = [
    current_file.parent.parent.parent / ".env",  # fastapi_app/.env
    current_file.parent.parent / ".env",          # app/.env
    Path(".env"),                                  # 当前目录
]

for env_path in possible_paths:
    if env_path.exists():
        print(f"Loading .env from: {env_path}")
        load_dotenv(env_path)
        break
else:
    print("Warning: No .env file found")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        extra="ignore",
        case_sensitive=False,
    )
    env: str = Field(default="dev")
    database_url: str = Field(default="sqlite:///./app.db")
    secret_key: str = Field(default="change-me")
    jwt_algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=60)
    rate_limit_per_minute: int = Field(default=60)
    admin_username: str | None = Field(default=None)
    admin_password: str | None = Field(default=None)
    llm_api_key: str | None = Field(default=None)
    llm_base_url: str | None = Field(default=None)
    llm_provider: str = Field(default="openai")
    llm_model: str = Field(default="gpt-4o-mini")
    vector_store_url: str | None = Field(default=None)
    cors_origins: list[str] = Field(default_factory=lambda: ["*"])
    
    @property
    def db_url(self) -> str:
        """别名，兼容现有代码"""
        return self.database_url


@lru_cache()
def get_settings() -> Settings:
    return Settings()
