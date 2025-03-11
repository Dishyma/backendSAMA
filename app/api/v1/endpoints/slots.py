# app/api/v1/endpoints/slots.py
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_teacher, get_current_user
from app.models.user import User
from app.schemas.slot import Slot, SlotCreate, SlotUpdate
from app.services.slot_service import slot_service

router = APIRouter()

@router.post("/", response_model=Slot)
def create_slot(
    *,
    db: Session = Depends(get_db),
    slot_in: SlotCreate,
    current_user: User = Depends(get_current_teacher),
) -> Any:
    """
    Create new slot. Only teachers can create slots for their classes.
    """
    try:
        slot = slot_service.create_slot(db=db, obj_in=slot_in, current_user=current_user)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    return slot

@router.get("/class/{class_id}", response_model=List[Slot])
def read_class_slots(
    *,
    db: Session = Depends(get_db),
    class_id: int,
) -> Any:
    """
    Retrieve all slots for a specific class.
    """
    slots = slot_service.get_slots_by_class(db=db, class_id=class_id)
    return slots

@router.get("/class/{class_id}/available", response_model=List[Slot])
def read_available_slots(
    *,
    db: Session = Depends(get_db),
    class_id: int,
) -> Any:
    """
    Retrieve all available slots for a specific class.
    """
    slots = slot_service.get_available_slots(db=db, class_id=class_id)
    return slots

@router.put("/{id}", response_model=Slot)
def update_slot(
    *,
    db: Session = Depends(get_db),
    id: int,
    slot_in: SlotUpdate,
    current_user: User = Depends(get_current_teacher),
) -> Any:
    """
    Update a slot. Only the teacher who owns the class can update its slots.
    """
    slot = slot_service.get_slot(db=db, id=id)
    if not slot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Slot not found",
        )
    try:
        slot = slot_service.update_slot(
            db=db, db_obj=slot, obj_in=slot_in, current_user=current_user
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )
    return slot

@router.delete("/{id}", response_model=Slot)
def delete_slot(
    *,
    db: Session = Depends(get_db),
    id: int,
    current_user: User = Depends(get_current_teacher),
) -> Any:
    """
    Delete a slot. Only the teacher who owns the class can delete its slots.
    """
    try:
        slot = slot_service.delete_slot(db=db, id=id, current_user=current_user)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND if str(e) == "Slot not found" else status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )
    return slot