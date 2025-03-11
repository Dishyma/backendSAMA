# app/models/class_.py
from sqlalchemy import Column, String, Float, Boolean, ForeignKey, Enum, Text, Integer
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
from app.models.enums import ClassCategory, ClassType


class Class(BaseModel):
    __tablename__ = "classes"

    title = Column(String, index=True)
    description = Column(Text)
    category = Column(Enum(ClassCategory))
    price = Column(Float)
    teacher_id = Column(Integer, ForeignKey("users.id"))
    location = Column(String, nullable=True)
    class_type = Column(Enum(ClassType), default=ClassType.IN_PERSON)
    willing_to_travel = Column(Boolean, default=False)
    travel_radius = Column(Float, nullable=True)

    # Relationships
    teacher = relationship("User", back_populates="classes")
    slots = relationship("Slot", back_populates="class_", cascade="all, delete-orphan")