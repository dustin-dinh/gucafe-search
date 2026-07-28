from functools import lru_cache
from typing import Annotated, Literal

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    app_name: str = "gucafe-api"
    app_version: str = "0.2.0"
    app_env: str = "development"
    debug: bool = False
    data_source: Literal["mock", "postgres"] = "mock"
    database_url: str | None = None
    cors_origins: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["http://localhost:5173"]
    )
    log_level: str = "INFO"
    jwt_secret: str | None = None
    jwt_algorithm: Literal["HS256"] = "HS256"
    jwt_access_token_expire_minutes: int = Field(default=60, ge=5, le=1440)
    admin_import_max_records: int = Field(default=500, ge=1, le=5000)

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: object) -> object:
        if isinstance(value, str) and not value.startswith("["):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @field_validator("debug", mode="before")
    @classmethod
    def parse_debug(cls, value: object) -> object:
        if isinstance(value, str):
            return value.casefold() in {"1", "true", "yes", "on"}
        return value

    @model_validator(mode="after")
    def require_production_jwt_secret(self) -> "Settings":
        if self.app_env.casefold() == "production" and not self.jwt_secret:
            raise ValueError("JWT_SECRET is required when APP_ENV=production")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
