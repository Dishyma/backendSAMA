from datetime import datetime
from typing import Optional
from pydantic import BaseModel

from app.models.booking_status import BookingStatus
from app.schemas.class_schema import ClassSlot
from app.schemas.user import User

# Base schema for booking
class BookingBase(BaseModel):
    slot_id: int
    status: BookingStatus = BookingStatus.CONFIRMED

# Schema for creating a booking
class BookingCreate(BookingBase):
    pass

# Schema for updating a booking
class BookingUpdate(BaseModel):
    status: Optional[BookingStatus] = None
    cancelled_by: Optional[str] = None  # 'student' o 'teacher'

# Schema for booking response
class Booking(BookingBase):
    id: int  # This is the booking ID
    student_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Schema for booking with related data
class BookingWithDetails(Booking):
    slot: Optional[ClassSlot] = None
    student: Optional[User] = None
    
    class Config:
        from_attributes = True
