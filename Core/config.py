
import os
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):

    APP_NAME: str = "COREENGINE"

    APP_ENV: str = "development"

    APP_DEBUG: bool = False

    DATABASE_URL: str = "sqlite:///./coreengine.db"

    SECRET_KEY: str = ""

    ENCRYPTION_KEY: str = ""

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    REDIS_URL: str = "redis://localhost:6379/0"

    LOG_LEVEL: str = "INFO"

    MAX_LOGIN_ATTEMPTS: int = 5

    ACCOUNT_LOCKOUT_MINUTES: int = 15

    SECURITY_MONITORING: bool = True

    CORS_ORIGINS: str = "http://localhost:8000"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def is_production(self):
        return self.APP_ENV.lower() == "production"

    @property
    def allowed_origins(self):
        return [
            origin.strip()
            for origin in self.CORS_ORIGINS.split(",")
            if origin.strip()
        ]


settings = Settings()


def validate_configuration():

    if settings.is_production:

        if not settings.SECRET_KEY:
            raise RuntimeError(
                "Production requires SECRET_KEY"
            )

        if not settings.ENCRYPTION_KEY:
            raise RuntimeError(
                "Production requires ENCRYPTION_KEY"
            )

        if settings.APP_DEBUG:
            raise RuntimeError(
                "Debug mode must be disabled in production"
            )

    if settings.ACCESS_TOKEN_EXPIRE_MINUTES <= 0:
        raise RuntimeError(
            "Token expiration must be positive"
        )

    if settings.MAX_LOGIN_ATTEMPTS < 1:
        raise RuntimeError(
            "Login attempts must be at least 1"
        )

    return True
