# app/models/booking.py
from sqlalchemy import Column, ForeignKey, Enum
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
from app.models.enums import BookingStatus


class Booking(BaseModel):
    __tablename__ = "bookings"

    slot_id = Column(ForeignKey("slots.id"), unique=True)
    student_id = Column(ForeignKey("users.id"))
    status = Column(Enum(BookingStatus), default=BookingStatus.PENDING)

    # Relationships
    slot = relationship("Slot", back_populates="booking")
    student = relationship("User", back_populates="bookings")