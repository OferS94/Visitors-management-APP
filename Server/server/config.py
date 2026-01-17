"""
Application configuration using Pydantic Settings.
Loads values from environment variables with validation.
"""

from functools import lru_cache
from typing import Literal

from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # -------------------------------------------------------------------------
    # Application
    # -------------------------------------------------------------------------
    app_name: str = "Visitor Management System"
    app_version: str = "0.1.0"
    environment: Literal["development", "staging", "production"] = "development"
    debug: bool = False
    log_level: str = "INFO"

    # -------------------------------------------------------------------------
    # Server
    # -------------------------------------------------------------------------
    host: str = "0.0.0.0"
    port: int = 8000
    allowed_origins: list[str] = Field(default=["http://localhost:3000"])

    # -------------------------------------------------------------------------
    # PostgreSQL
    # -------------------------------------------------------------------------
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_user: str = "postgres"
    postgres_password: str = "postgres"
    postgres_db: str = "visitor_management"
    postgres_pool_min: int = 2
    postgres_pool_max: int = 10

    @computed_field  # type: ignore[misc]
    @property
    def database_url(self) -> str:
        """Async database URL for SQLAlchemy."""
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @computed_field  # type: ignore[misc]
    @property
    def database_url_sync(self) -> str:
        """Sync database URL for Alembic migrations."""
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    # -------------------------------------------------------------------------
    # Redis
    # -------------------------------------------------------------------------
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_password: str | None = None
    redis_db: int = 0

    @computed_field  # type: ignore[misc]
    @property
    def redis_url(self) -> str:
        """Redis connection URL."""
        if self.redis_password:
            return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/{self.redis_db}"
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"

    # -------------------------------------------------------------------------
    # JWT Authentication
    # -------------------------------------------------------------------------
    jwt_secret_key: str = Field(default="change-me-in-production")
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30
    jwt_refresh_token_expire_days: int = 7

    # -------------------------------------------------------------------------
    # Device Binding
    # -------------------------------------------------------------------------
    device_binding_enabled: bool = True
    max_devices_per_user: int = 3

    # -------------------------------------------------------------------------
    # AWS S3
    # -------------------------------------------------------------------------
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_region: str = "us-east-1"
    s3_bucket_name: str = "visitor-management-files"
    s3_presign_expire_seconds: int = 3600

    # -------------------------------------------------------------------------
    # Encryption
    # -------------------------------------------------------------------------
    field_encryption_key: str = Field(default="change-me-generate-key")
    hmac_secret_key: str = Field(default="change-me-generate-key")

    # -------------------------------------------------------------------------
    # File Upload
    # -------------------------------------------------------------------------
    max_file_size_mb: int = 5
    allowed_file_types: list[str] = Field(
        default=["image/jpeg", "image/png", "application/pdf"]
    )

    # -------------------------------------------------------------------------
    # Retention
    # -------------------------------------------------------------------------
    onetime_visitor_photo_retention_hours: int = 48
    service_provider_photo_retention_days: int = 365

    # -------------------------------------------------------------------------
    # Rate Limiting
    # -------------------------------------------------------------------------
    rate_limit_enabled: bool = True
    rate_limit_requests_per_minute: int = 60

    # -------------------------------------------------------------------------
    # WebSocket
    # -------------------------------------------------------------------------
    ws_heartbeat_interval_seconds: int = 30
    ws_reconnect_window_seconds: int = 300

    # -------------------------------------------------------------------------
    # Push Notifications (optional)
    # -------------------------------------------------------------------------
    apns_key_id: str | None = None
    apns_team_id: str | None = None
    apns_bundle_id: str | None = None
    fcm_project_id: str | None = None


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
