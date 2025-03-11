# app/schemas/booking.py
from typing import Optional
from pydantic import BaseModel
from datetime import datetime


class BookingBase(BaseModel):
    slot_id: int
    status: str = "confirmed"


class BookingCreate(BookingBase):
    pass


class BookingUpdate(BaseModel):
    status: Optional[str] = None


class BookingInDBBase(BookingBase):
    id: int
    student_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class Booking(BookingInDBBase):
    pass