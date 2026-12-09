"""Environment-based production settings; secrets stay outside source control."""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./data/students.db"
    app_env: str = "development"
    log_level: str = "INFO"
    app_name: str = "Student Manager"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
