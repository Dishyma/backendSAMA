from typing import Any, Dict, Optional, Union

from sqlalchemy.orm import Session

from app.core.security import get_password_hash, verify_password
from app.core.password_validation import validate_password
from fastapi import HTTPException
from app.models.user import User, UserRole
from app.models.role import Role
from app.schemas.user import UserCreate, UserUpdate


def get_user(db: Session, user_id: int) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == email).first()


def get_users(
    db: Session, skip: int = 0, limit: int = 100, role: Optional[str] = None
) -> list[User]:
    query = db.query(User)
    if role:
        # Filtrar usuarios que tengan el rol especificado
        role_obj = db.query(Role).filter(Role.name == role).first()
        if role_obj:
            query = query.join(User.roles).filter(Role.id == role_obj.id)
    return query.offset(skip).limit(limit).all()


def create_user(db: Session, user_in: UserCreate, force_active: bool = False) -> User:
    is_valid, error_message = validate_password(user_in.password)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_message)

    db_user = User(
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
        first_name=user_in.first_name,
        last_name=user_in.last_name,
        # Ya no usamos el campo role
        # role=user_in.role,
        is_active=force_active,  # Solo activo si force_active es True (ej: para admin)
        bio=user_in.bio,
        profile_picture=user_in.profile_picture,
        address=user_in.address,
        city=user_in.city,
        country=user_in.country,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user(
    db: Session, db_obj: User, obj_in: Union[UserUpdate, Dict[str, Any]]
) -> User:
    if isinstance(obj_in, dict):
        update_data = obj_in
    else:
        update_data = obj_in.dict(exclude_unset=True)
    if update_data.get("password"):
        hashed_password = get_password_hash(update_data["password"])
        del update_data["password"]
        update_data["hashed_password"] = hashed_password
    for field, value in update_data.items():
        setattr(db_obj, field, value)
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj


def delete_user(db: Session, db_obj: User) -> User:
    db.delete(db_obj)
    db.commit()
    return db_obj

def deactivate_user(db: Session, db_obj: User) -> User:
    """Desactiva un usuario sin eliminarlo de la base de datos."""
    db_obj.is_active = False
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj


def authenticate(db: Session, email: str, password: str) -> Optional[User]:
    user = get_user_by_email(db, email=email)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user