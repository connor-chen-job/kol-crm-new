import logging
import os
import secrets

from pydantic_settings import BaseSettings, SettingsConfigDict

_logger = logging.getLogger(__name__)

_INSECURE_DEFAULT_KEY = "change-me-in-production-use-a-real-secret-key"

_is_production = os.getenv("ENV", "development").lower() in ("production", "prod")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    APP_NAME: str = "KOL CRM"

    # Database — MUST be set via DATABASE_URL env var (or .env file)
    DATABASE_URL: str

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

# --- Security guardrails ---------------------------------------------------

if _is_production and settings.SECRET_KEY == _INSECURE_DEFAULT_KEY:
    raise RuntimeError(
        "SECRET_KEY is not set. Refusing to start in production with the default key. "
        "Generate one with: openssl rand -hex 32"
    )

if settings.SECRET_KEY == _INSECURE_DEFAULT_KEY:
    settings.SECRET_KEY = secrets.token_hex(32)
    _logger.warning(
        "SECRET_KEY not set — using random key. Sessions will not survive restarts. "
        "Set SECRET_KEY env var in production (generate with: openssl rand -hex 32)."
    )
