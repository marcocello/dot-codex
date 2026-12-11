from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, ValidationInfo, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / "deployments" / "local" / ".env",
        extra="ignore"
    )

    db_port: int = Field(default=5432, ge=1, le=65535)
    postgres_password: SecretStr | None = None
    database_url: str = ""

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    log_format: Literal["text", "json"] = "text"

    @field_validator("database_url")
    @classmethod
    def resolve_database_url(cls, value: str, info: ValidationInfo) -> str:
        if value:
            return value
        password = info.data.get("postgres_password")
        if password is None or not password.get_secret_value():
            raise ValueError("set DATABASE_URL or POSTGRES_PASSWORD")
        return URL.create(
            "postgresql+psycopg",
            username="app",
            password=password.get_secret_value(),
            host="127.0.0.1",
            port=info.data.get("db_port", 5432),
            database="app",
            query={"connect_timeout": "5"},
        ).render_as_string(hide_password=False)
