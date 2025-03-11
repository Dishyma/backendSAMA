# app/api/v1/endpoints/bookings.py
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.booking import Booking
from app.services.booking_service import booking_service

router = APIRouter()

@router.post("/slots/{slot_id}/book", response_model=Booking)
def book_slot(
    *,
    db: Session = Depends(get_db),
    slot_id: int,
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Book a slot.
    """
    try:
        booking = booking_service.book_slot(
            db=db, slot_id=slot_id, student=current_user
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    return booking

@router.post("/{id}/cancel", response_model=Booking)
def cancel_booking(
    *,
    db: Session = Depends(get_db),
    id: int,
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Cancel a booking. Only the student who made the booking can cancel it.
    """
    try:
        booking = booking_service.cancel_booking(
            db=db, id=id, current_user=current_user
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND if str(e) == "Booking not found" else status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )
    return booking

@router.get("/my-bookings", response_model=List[Booking])
def read_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Retrieve all bookings for the current user.
    """
    bookings = booking_service.get_student_bookings(db=db, student_id=current_user.id)
    return bookings