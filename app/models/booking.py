# app/models/booking.py
"""
Booking model module for the QuieroAprender application.

This module defines the Booking model which represents class reservations
made by students. Each booking connects a student with a specific time slot
for a class and tracks the status of the reservation (pending, confirmed,
cancelled, etc.).
"""

from sqlalchemy import Column, ForeignKey, Enum
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
from app.models.enums import BookingStatus


class Booking(BaseModel):
    """
    Booking model representing a student's reservation for a class slot.

    This model manages the connection between students and class time slots,
    tracking the status of each booking. It ensures that each slot can only
    be booked by one student at a time through a unique constraint on slot_id.

    Attributes:
        slot_id (int): Foreign key to the time slot being booked (unique)
        student_id (int): Foreign key to the student making the booking
        status (BookingStatus): Current status of the booking (PENDING/CONFIRMED/CANCELLED)
        slot (Slot): Relationship to the booked time slot
        student (User): Relationship to the student who made the booking
    
    Note:
        The slot_id is marked as unique to ensure that each time slot can
        only be booked by one student at a time.
    """
    __tablename__ = "bookings"

    # Booking information
    slot_id = Column(ForeignKey("slots.id"), unique=True)
    student_id = Column(ForeignKey("users.id"))
    status = Column(Enum(BookingStatus), default=BookingStatus.PENDING)

    # Relationships
    slot = relationship("Slot", back_populates="booking")
    student = relationship("User", back_populates="bookings")