from datetime import timedelta
from typing import Optional, List
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.security import create_access_token, verify_password, get_password_hash
from app.core.password_validation import validate_password
from fastapi import HTTPException
from app.repositories import users as users_repository
from app.schemas.user import UserCreate
from app.models.user import User, UserRole
from app.services.role import role_service

class AuthService:
    @staticmethod
    def authenticate(db: Session, email: str, password: str) -> Optional[User]:
        user = users_repository.get_user_by_email(db, email=email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user
    
    @staticmethod
    def create_access_token(user_id: int) -> str:
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        return create_access_token(
            subject=str(user_id),
            expires_delta=access_token_expires
        )
    
    @staticmethod
    def register_user(db: Session, user_in: UserCreate) -> User:
        user = users_repository.get_user_by_email(db, email=user_in.email)
        if user:
            return None
        
        # Crear el usuario sin roles inicialmente
        user = users_repository.create_user(db, user_in)
        
        # Asignar el rol especificado en user_in o el rol predeterminado (estudiante)
        default_role = "student"
        if hasattr(user_in, "roles") and user_in.roles:
            for role_name in user_in.roles:
                role_service.add_role_to_user(db, user, role_name)
        else:
            # Si no se especificaron roles, asignar el rol predeterminado
            role_service.add_role_to_user(db, user, default_role)
        
        return user
    
    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        return users_repository.get_user_by_email(db, email=email)
    
    @staticmethod
    def change_password(db: Session, user: User, new_password: str) -> User:
        is_valid, error_message = validate_password(new_password)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_message)
            
        user.hashed_password = get_password_hash(new_password)
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
        
    @staticmethod
    def verify_password(current_password: str, hashed_password: str) -> bool:
        """Verifica si la contraseña actual es correcta"""
        return verify_password(current_password, hashed_password)

auth_service = AuthService()