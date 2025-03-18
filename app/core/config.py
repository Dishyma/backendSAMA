# app/core/config.py
from typing import Any, Dict, List, Optional
from pydantic import Field, PostgresDsn, EmailStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
import secrets


class Settings(BaseSettings):
    PROJECT_NAME: str = "QuieroAprender API"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = Field(default=secrets.token_urlsafe(32))
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days

    ALGORITHM: str = "HS256"

    # Database
    POSTGRES_SERVER: str = Field(default="db")
    POSTGRES_USER: str = Field(default="postgres")
    POSTGRES_PASSWORD: str = Field(default="password")
    POSTGRES_DB: str = Field(default="quieroaprender")
    DATABASE_URI: Optional[str] = None

    @field_validator("DATABASE_URI", mode="before")
    def assemble_db_connection(cls, v: Optional[str], info) -> Any:
        if isinstance(v, str):
            return v

        values = info.data
        # Construir la URL como una cadena en lugar de un objeto PostgresDsn
        return f"postgresql://{values.get('POSTGRES_USER')}:{values.get('POSTGRES_PASSWORD')}@{values.get('POSTGRES_SERVER')}/{values.get('POSTGRES_DB')}"

    # Admin user
    FIRST_ADMIN_EMAIL: EmailStr = Field(default="admin@example.com")
    FIRST_ADMIN_PASSWORD: str = Field(default="adminpassword")

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = ["*"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()