# app/api/v1/endpoints/users.py
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_admin, get_current_user
from app.models.user import User
from app.models.enums import  UserRole
from app.schemas.user import User as UserSchema, UserUpdate
from app.repository.user import user_repository

router = APIRouter()

@router.get("/", response_model=List[UserSchema])
def read_users(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_admin),
) -> Any:
    """
    Retrieve users. Only admin users can access this endpoint.
    """
    users = user_repository.get_multi(db, skip=skip, limit=limit)
    return users

@router.put("/me", response_model=UserSchema)
def update_user_me(
    *,
    db: Session = Depends(get_db),
    user_in: UserUpdate,
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Update own user.
    """
    user = user_repository.update(db, db_obj=current_user, obj_in=user_in)
    return user

@router.get("/teachers", response_model=List[UserSchema])
def read_teachers(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve all teachers.
    """
    teachers = db.query(User).filter(User.role == UserRole.TEACHER).offset(skip).limit(limit).all()
    return teachers