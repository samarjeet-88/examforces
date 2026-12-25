from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

AppEnv = Literal["local", "staging", "production", "test"]
LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = Field(default="examforces-backend", min_length=1)
    app_env: AppEnv = Field(default="local")
    app_debug: bool = Field(default=False)

    database_url: str = Field(
        default="postgres://postgres:postgres@localhost:5432/examforces?sslmode=disable",
    )
    db_pool_min_size: int = Field(default=2, ge=1)
    db_pool_max_size: int = Field(default=10, ge=1)
    db_pool_max_lifetime_sec: float = Field(default=1800.0, gt=0)
    db_pool_max_idle_sec: float = Field(default=300.0, gt=0)
    db_pool_acquire_timeout_sec: float = Field(default=10.0, gt=0)
    db_pool_reconnect_timeout_sec: float = Field(default=60.0, gt=0)
    db_connect_timeout_sec: int = Field(default=5, gt=0)
    db_keepalives: bool = Field(default=True)
    db_keepalives_idle_sec: int = Field(default=30, gt=0)
    db_keepalives_interval_sec: int = Field(default=10, gt=0)
    db_keepalives_count: int = Field(default=5, gt=0)
    db_statement_timeout_ms: int = Field(default=10000, gt=0)
    db_idle_in_transaction_timeout_ms: int = Field(default=30000, gt=0)
    db_slow_query_threshold_ms: int = Field(default=500, gt=0)
    db_application_name: str = Field(default="examforces-backend", min_length=1)

    redis_url: str = Field(default="redis://localhost:6379/0")
    redis_max_connections: int = Field(default=20, ge=1)
    redis_socket_timeout_sec: float = Field(default=5.0, gt=0)
    redis_connect_timeout_sec: float = Field(default=5.0, gt=0)
    redis_health_check_interval_sec: int = Field(default=30, ge=0)
    redis_decode_responses: bool = Field(default=True)

    log_level: LogLevel = Field(default="INFO")
    log_json: bool = Field(default=False)

    gemini_api_key: str = Field(default="")
    gemini_model: str = Field(default="gemini-2.5-flash", min_length=1)
    gemini_fallback_models: str = Field(
        default=(
            "gemini-3.8-flash,gemini-3.7-flash,gemini-3.5-flash-lite,"
            "gemini-3.1-flash-lite,gemini-4-helium,gemini-4-hydrogen"
        )
    )
    gemini_embedding_model: str = Field(default="gemini-embedding-2", min_length=1)
    gemini_embedding_dim: int = Field(default=768, ge=1)
    gemini_temperature: float = Field(default=0.0, ge=0.0, le=2.0)
    gemini_request_delay_sec: float = Field(default=4.0, ge=0.0)

    storage_provider: Literal["s3"] = Field(default="s3")
    aws_access_key_id: str = Field(default="")
    aws_secret_access_key: str = Field(default="")
    aws_region: str = Field(default="ap-south-1", min_length=1)
    aws_s3_bucket: str = Field(default="")

    pipeline_render_dpi: int = Field(default=200, ge=150, le=600)
    pipeline_prompt_version: str = Field(default="v1", min_length=1)

    jwt_secret_key: str = Field(default="change-me-in-env-min-32-chars-dev-only", min_length=16)
    jwt_algorithm: str = Field(default="HS256", min_length=1)
    access_token_expire_minutes: int = Field(default=15, ge=1)
    refresh_token_expire_days: int = Field(default=7, ge=1)
    cookie_secure: bool = Field(default=False)
    frontend_url: str = Field(default="http://localhost:5173", min_length=1)
    google_client_id: str = Field(default="")

    meilisearch_url: str = Field(default="http://localhost:7700", min_length=1)
    meilisearch_master_key: str = Field(default="dev-master-key-change-me")
    meilisearch_questions_index: str = Field(default="questions", min_length=1)
    meilisearch_sync_on_startup: bool = Field(default=True)

    @field_validator("database_url")
    @classmethod
    def _validate_database_url(cls, value: str) -> str:
        if not value.startswith(("postgres://", "postgresql://")):
            raise ValueError("DATABASE_URL must start with 'postgres://' or 'postgresql://'")
        return value

    @field_validator("redis_url")
    @classmethod
    def _validate_redis_url(cls, value: str) -> str:
        if not value.startswith(("redis://", "rediss://")):
            raise ValueError("REDIS_URL must start with 'redis://' or 'rediss://'")
        return value

    @field_validator("log_level", mode="before")
    @classmethod
    def _normalize_log_level(cls, value: object) -> object:
        if isinstance(value, str):
            return value.upper()
        return value

    @model_validator(mode="after")
    def _validate_pool_sizes(self) -> Settings:
        if self.db_pool_min_size > self.db_pool_max_size:
            raise ValueError(
                f"db_pool_min_size ({self.db_pool_min_size}) must be <= "
                f"db_pool_max_size ({self.db_pool_max_size})"
            )
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
