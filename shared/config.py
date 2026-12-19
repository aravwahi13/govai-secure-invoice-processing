from functools import lru_cache
from pathlib import Path
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    environment: str = "development"
    database_url: str = "sqlite:///./govai.db"
    jwt_secret: str = "development-only-change-me-please"
    encryption_key: str = ""
    audit_hmac_key: str = "development-audit-key"
    access_token_minutes: int = 15
    refresh_token_days: int = 7
    max_upload_bytes: int = 10 * 1024 * 1024
    provider: str = "mock"
    external_llm: bool = False
    upload_dir: Path = Path("data/uploads")
    cors_origins: str = "http://localhost:8501"
    admin_email: str | None = None
    admin_password: str | None = None

    @field_validator("jwt_secret")
    @classmethod
    def protect_production(cls, value: str) -> str:
        if len(value) < 16:
            raise ValueError("JWT secret must be at least 16 characters")
        return value


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    if settings.environment == "production" and "development" in settings.jwt_secret:
        raise RuntimeError("production requires a non-default JWT secret")
    return settings
