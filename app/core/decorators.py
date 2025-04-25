from functools import wraps
from typing import Callable, Generator

from fastapi import HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.user import User, UserRole
from app.services.users import user_service
from app.services.role import role_service
from app.schemas.token import TokenPayload

# Definimos el esquema OAuth2 para obtener el token
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# Funciones de dependencia para FastAPI

def get_db() -> Generator:
    """
    Obtiene una sesión de base de datos.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)) -> User:
    """
    Verifica el token JWT y obtiene el usuario actual.
    """
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        token_data = TokenPayload(sub=payload.get("sub"))
    except (JWTError, ValidationError):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Could not validate credentials",
        )
        
    user = user_service.get_user(db, user_id=int(token_data.sub))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    return user


def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """
    Verifica que el usuario esté activo.
    """
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


def get_current_admin_user(current_user: User = Depends(get_current_user)) -> User:
    """
    Verifica que el usuario sea administrador.
    """
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
        
    if not role_service.has_role(current_user, "admin"):
        raise HTTPException(
            status_code=403, detail="The user doesn't have enough privileges"
        )
        
    return current_user


def get_current_teacher_user(current_user: User = Depends(get_current_user)) -> User:
    """
    Verifica que el usuario sea profesor.
    """
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
        
    if not role_service.has_role(current_user, "teacher"):
        raise HTTPException(
            status_code=403, detail="Teacher privileges required"
        )
        
    return current_user


def get_current_admin_or_teacher_user(current_user: User = Depends(get_current_user)) -> User:
    """
    Verifica que el usuario sea administrador o profesor.
    """
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
        
    if not role_service.has_any_role(current_user, ["admin", "teacher"]):
        raise HTTPException(
            status_code=403, detail="Admin or teacher privileges required"
        )
        
    return current_user


# Decoradores para compatibilidad con código existente

def admin_required():
    """
    Decorador que verifica que el usuario sea administrador.
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            current_user = kwargs.get('current_user')
            if not current_user or not role_service.has_role(current_user, "admin"):
                raise HTTPException(
                    status_code=403,
                    detail="Admin privileges required"
                )
            return func(*args, **kwargs)
        return wrapper
    return decorator


def teacher_required():
    """
    Decorador que verifica que el usuario sea profesor.
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            current_user = kwargs.get('current_user')
            if not current_user or not role_service.has_role(current_user, "teacher"):
                raise HTTPException(
                    status_code=403,
                    detail="Teacher privileges required"
                )
            return func(*args, **kwargs)
        return wrapper
    return decorator


def all_users():
    """
    Decorador que verifica que el usuario esté autenticado.
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            current_user = kwargs.get('current_user')
            if not current_user:
                raise HTTPException(
                    status_code=401,
                    detail="Authentication required"
                )
            return func(*args, **kwargs)
        return wrapper
    return decorator


def check_user_permission():
    """
    Decorador que verifica los permisos del usuario para acceder a la información de otro usuario.
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            current_user = kwargs.get('current_user')
            user_id = kwargs.get('user_id')
            
            if not current_user:
                raise HTTPException(
                    status_code=401,
                    detail="Authentication required"
                )
            
            # Admin puede acceder a cualquier usuario
            if role_service.has_role(current_user, "admin"):
                return func(*args, **kwargs)
            
            # Profesor puede acceder a estudiantes y a sí mismo
            if role_service.has_role(current_user, "teacher"):
                target_user = kwargs.get('db').query(User).filter(User.id == user_id).first()
                if target_user and (role_service.has_role(target_user, "student") or target_user.id == current_user.id):
                    return func(*args, **kwargs)
            
            # Usuario normal solo puede acceder a su propia información
            if str(current_user.id) == str(user_id):
                return func(*args, **kwargs)
            
            raise HTTPException(
                status_code=403,
                detail="Not enough permissions to access this user's information"
            )
        return wrapper
    return decorator
