# app/core/config.py
"""
Configuration module for the QuieroAprender API.

This module defines the application settings using Pydantic BaseSettings.
It handles configuration for:
- API basic information
- Security settings
- Database connection
- Admin user defaults
- CORS configuration

Settings can be overridden using environment variables or a .env file.
"""

from typing import Any, Dict, List, Optional
from pydantic import Field, PostgresDsn, EmailStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
import secrets


class Settings(BaseSettings):
    """
    Application settings class that manages all configuration variables.
    
    Attributes:
        PROJECT_NAME (str): Name of the project
        API_V1_STR (str): API version 1 prefix for all endpoints
        SECRET_KEY (str): Secret key for JWT token generation
        ACCESS_TOKEN_EXPIRE_MINUTES (int): JWT token expiration time in minutes
        ALGORITHM (str): Algorithm used for JWT token generation
        POSTGRES_SERVER (str): PostgreSQL server hostname
        POSTGRES_USER (str): PostgreSQL username
        POSTGRES_PASSWORD (str): PostgreSQL password
        POSTGRES_DB (str): PostgreSQL database name
        DATABASE_URI (Optional[str]): Complete database connection URI
        FIRST_ADMIN_EMAIL (EmailStr): Default admin user email
        FIRST_ADMIN_PASSWORD (str): Default admin user password
        BACKEND_CORS_ORIGINS (List[str]): List of allowed CORS origins
    """
    
    PROJECT_NAME: str = "QuieroAprender API"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = Field(default=secrets.token_urlsafe(32))
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days

    ALGORITHM: str = "HS256"

    # Database configuration
    POSTGRES_SERVER: str = Field(default="db")
    POSTGRES_USER: str = Field(default="postgres")
    POSTGRES_PASSWORD: str = Field(default="password")
    POSTGRES_DB: str = Field(default="quieroaprender")
    DATABASE_URI: Optional[str] = None

    @field_validator("DATABASE_URI", mode="before")
    def assemble_db_connection(cls, v: Optional[str], info) -> Any:
        """
        Constructs the database connection URI from individual components.

        Args:
            v (Optional[str]): Existing DATABASE_URI value if provided
            info: Validation context containing all field values

        Returns:
            str: Complete PostgreSQL connection URI
        """
        if isinstance(v, str):
            return v

        values = info.data
        # Build the URL as a string instead of PostgresDsn object
        return f"postgresql://{values.get('POSTGRES_USER')}:{values.get('POSTGRES_PASSWORD')}@{values.get('POSTGRES_SERVER')}/{values.get('POSTGRES_DB')}"

    # Admin user default credentials
    FIRST_ADMIN_EMAIL: EmailStr = Field(default="admin@example.com")
    FIRST_ADMIN_PASSWORD: str = Field(default="adminpassword")

    # CORS configuration
    BACKEND_CORS_ORIGINS: List[str] = ["*"]  # Allow all origins in development

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


# Global settings instance
settings = Settings()