from datetime import timedelta

from pydantic import field_validator
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, SettingsConfigDict


class BaseConfig(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    ENV: str = "production"
    DEBUG: bool = False
    TESTING: bool = False
    LOG_LEVEL: str = "INFO"
    SECRET_KEY: str
    JWT_SECRET_KEY: str
    SQLALCHEMY_DATABASE_URI: str
    JWT_ACCESS_TOKEN_EXPIRES: timedelta = timedelta(minutes=15)
    MAX_CONTENT_LENGTH: int = 1_048_576
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
    RATELIMIT_STORAGE_URI: str = "redis://redis:6379/2"
    TRUSTED_PROXIES: int = 0
    CELERY_BROKER_URL: str = "redis://redis:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://redis:6379/1"


class DevelopmentConfig(BaseConfig):
    ENV: str = "development"
    DEBUG: bool = True
    LOG_LEVEL: str = "DEBUG"


class TestingConfig(BaseConfig):
    ENV: str = "testing"
    TESTING: bool = True
    SECRET_KEY: str = "test-secret-key-at-least-32-bytes-long"
    JWT_SECRET_KEY: str = "test-jwt-secret-key-at-least-32-bytes"
    SQLALCHEMY_DATABASE_URI: str = "sqlite:///:memory:"
    RATELIMIT_STORAGE_URI: str = "memory://"

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        return (init_settings,)  # never read env vars or .env in tests


class ProductionConfig(BaseConfig):
    # Keeps secret values out of startup error messages.
    model_config = SettingsConfigDict(hide_input_in_errors=True)

    @field_validator("SECRET_KEY", "JWT_SECRET_KEY")
    @classmethod
    def reject_weak_secret(cls, value: str) -> str:
        if len(value.encode()) < 32 or value.startswith("change-me"):
            raise ValueError("must be at least 32 bytes and not the example value")
        return value
