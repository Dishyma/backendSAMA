# app/models/slot.py
from sqlalchemy import Column, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from app.models.base import BaseModel


class Slot(BaseModel):
    __tablename__ = "slots"

    class_id = Column(ForeignKey("classes.id"))
    start_time = Column(DateTime, index=True)
    end_time = Column(DateTime)
    is_available = Column(Boolean, default=True)

    # Relationships
    class_ = relationship("Class", back_populates="slots")
    booking = relationship("Booking", back_populates="slot", uselist=False, cascade="all, delete-orphan")