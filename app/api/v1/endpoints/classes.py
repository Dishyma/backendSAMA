# app/api/v1/endpoints/classes.py
from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_teacher, get_current_user
from app.models.user import User
from app.models.enums import ClassCategory
from app.schemas.class_ import Class, ClassCreate, ClassUpdate
from app.services.class_service import class_service

router = APIRouter()

@router.post("/", response_model=Class)
def create_class(
    *,
    db: Session = Depends(get_db),
    class_in: ClassCreate,
    current_user: User = Depends(get_current_teacher),
) -> Any:
    """
    Create new class. Only teachers can create classes.
    """
    class_obj = class_service.create_class(db=db, obj_in=class_in, teacher=current_user)
    return class_obj

@router.get("/", response_model=List[Class])
def read_classes(
    db: Session = Depends(get_db),
    category: Optional[ClassCategory] = None,
    location: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve classes with optional filtering by category and location.
    """
    classes = class_service.search_classes(
        db=db, category=category, location=location, skip=skip, limit=limit
    )
    return classes

@router.get("/my-classes", response_model=List[Class])
def read_my_classes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
) -> Any:
    """
    Retrieve all classes for the current teacher.
    """
    classes = class_service.get_classes_by_teacher(db=db, teacher_id=current_user.id)
    return classes

@router.get("/{id}", response_model=Class)
def read_class(
    *,
    db: Session = Depends(get_db),
    id: int,
) -> Any:
    """
    Get class by ID.
    """
    class_obj = class_service.get_class(db=db, id=id)
    if not class_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Class not found",
        )
    return class_obj

@router.put("/{id}", response_model=Class)
def update_class(
    *,
    db: Session = Depends(get_db),
    id: int,
    class_in: ClassUpdate,
    current_user: User = Depends(get_current_teacher),
) -> Any:
    """
    Update a class. Only the teacher who created the class can update it.
    """
    class_obj = class_service.get_class(db=db, id=id)
    if not class_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Class not found",
        )
    try:
        class_obj = class_service.update_class(
            db=db, db_obj=class_obj, obj_in=class_in, current_user=current_user
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )
    return class_obj

@router.delete("/{id}", response_model=Class)
def delete_class(
    *,
    db: Session = Depends(get_db),
    id: int,
    current_user: User = Depends(get_current_teacher),
) -> Any:
    """
    Delete a class. Only the teacher who created the class can delete it.
    """
    try:
        class_obj = class_service.delete_class(db=db, id=id, current_user=current_user)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND if str(e) == "Class not found" else status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )
    return class_obj