import secrets
import os
from typing import Optional, Dict, Any

from pydantic import PostgresDsn, validator, EmailStr, Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = secrets.token_urlsafe(32)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Database configuration
    DATABASE_URL: PostgresDsn
    
    # CORS configuration
    BACKEND_CORS_ORIGINS: list[str] = ["*"]
    
    # Initial admin user setup
    FIRST_SUPERUSER: Optional[str] = None
    FIRST_SUPERUSER_PASSWORD: Optional[str] = None

    # Email settings
    SMTP_TLS: bool = True  # Usado para STARTTLS
    SMTP_PORT: int = 587
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_USER: str
    SMTP_PASSWORD: str
    EMAILS_FROM_EMAIL: str
    EMAILS_FROM_NAME: str = "Class Scheduler"
    
    # Server settings
    SERVER_HOST: str = "http://localhost:8000"
    FRONTEND_URL: str = "http://localhost:4200"  # URL del frontend para redirecciones
    PROJECT_NAME: str = "Class Scheduler"
    
    # Email verification settings
    EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS: int = 48
    PASSWORD_RESET_TOKEN_EXPIRE_HOURS: int = 24
    
    # Firebase Storage settings
    FIREBASE_CREDENTIALS_PATH: Optional[str] = None
    FIREBASE_CREDENTIALS: Optional[str] = None
    FIREBASE_STORAGE_BUCKET: Optional[str] = None
    
    # Google Maps API settings
    GOOGLE_MAPS_API_KEY: Optional[str] = None
    
    # Google Calendar API settings
    GOOGLE_CALENDAR_CREDENTIALS_FILE: Optional[str] = None
    GOOGLE_CALENDAR_ID: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()