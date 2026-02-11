from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_BUILD: str = "local"
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Best Catalog"
    API_KEY: str = "16-char minimum!"
    API_KEY_NAME: str = "X-API-Key"
    DATABASE_URL: str = "sqlite+aiosqlite:///./storage/app.db"
    BACKEND_CORS_ORIGINS: list[str] = ["*"]
    DEBUG: bool = False

    model_config = SettingsConfigDict(
        env_file = ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
