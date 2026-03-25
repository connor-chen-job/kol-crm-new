import logging
import secrets

from pydantic_settings import BaseSettings, SettingsConfigDict

_logger = logging.getLogger(__name__)

_INSECURE_DEFAULT_KEY = "change-me-in-production-use-a-real-secret-key"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    APP_NAME: str = "KOL CRM"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://kol_user:kol_pass@db:5432/kol_crm"

    # Redis
    REDIS_URL: str = "redis://redis:6379/0"

    # Auth / JWT — MUST be set via SECRET_KEY env var in production
    SECRET_KEY: str = _INSECURE_DEFAULT_KEY
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # AI
    AI_API_KEY: str = ""
    AI_PROVIDER: str = "anthropic"

    # Kaito API (free yaps endpoint — get key from support@kaito.ai)
    KAITO_API_KEY: str = ""

    # YouTube Data API v3
    YOUTUBE_API_KEY: str = ""

    # CORS
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
    ]


settings = Settings()

if settings.SECRET_KEY == _INSECURE_DEFAULT_KEY:
    settings.SECRET_KEY = secrets.token_hex(32)
    _logger.warning(
        "SECRET_KEY not set — using random key. Sessions will not survive restarts. "
        "Set SECRET_KEY env var in production (generate with: openssl rand -hex 32)."
    )
