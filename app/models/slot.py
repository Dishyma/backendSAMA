# app/models/slot.py
"""
Time slot model module for the QuieroAprender application.

This module defines the Slot model which represents available time slots
for classes. Each slot represents a specific time period when a class
can be booked by students. The model tracks availability and maintains
relationships with both the class and any associated booking.
"""

from sqlalchemy import Column, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from app.models.base import BaseModel


class Slot(BaseModel):
    """
    Time slot model representing available periods for class bookings.

    This model stores information about specific time periods when a class
    can be conducted. It tracks the start and end times, availability status,
    and maintains relationships with both the parent class and any booking
    made for this slot.

    Attributes:
        class_id (int): Foreign key to the associated class
        start_time (datetime): Start time of the slot
        end_time (datetime): End time of the slot
        is_available (bool): Whether the slot is available for booking
        class_ (Class): Relationship to the parent class
        booking (Booking): One-to-one relationship with a booking, if any
    
    Note:
        The booking relationship is configured as one-to-one (uselist=False)
        and will automatically delete the booking if the slot is deleted
        (cascade="all, delete-orphan").
    """
    __tablename__ = "slots"

    # Slot information
    class_id = Column(ForeignKey("classes.id"))
    start_time = Column(DateTime, index=True)
    end_time = Column(DateTime)
    is_available = Column(Boolean, default=True)

    # Relationships
    class_ = relationship("Class", back_populates="slots")
    booking = relationship("Booking", back_populates="slot", uselist=False, cascade="all, delete-orphan")