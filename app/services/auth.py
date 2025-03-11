# app/services/auth.py
from datetime import timedelta
from typing import Optional

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import create_access_token
from app.models.user import User
from app.repository.user import user_repository
from app.schemas.token import Token


class AuthService:
    def authenticate_user(self, db: Session, email: str, password: str) -> Optional[User]:
        return user_repository.authenticate(db=db, email=email, password=password)

    def create_access_token(self, user_id: int) -> Token:
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            subject=user_id, expires_delta=access_token_expires
        )
        return Token(access_token=access_token, token_type="bearer")


auth_service = AuthService()