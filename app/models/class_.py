# app/models/class_.py
"""
Class model module for the QuieroAprender application.

This module defines the Class model which represents educational classes
or courses that teachers can offer and students can book. It includes
information about the class content, pricing, location options, and
scheduling through time slots.
"""

from sqlalchemy import Column, String, Float, Boolean, ForeignKey, Enum, Text, Integer
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
from app.models.enums import ClassCategory, ClassType


class Class(BaseModel):
    """
    Class model representing an educational offering in the system.

    This model stores information about classes that teachers can create
    and students can book. It includes details about the class content,
    pricing, location preferences, and maintains relationships with
    teachers and time slots.

    Attributes:
        title (str): Title of the class
        description (Text): Detailed description of the class content
        category (ClassCategory): Category/subject of the class
        price (float): Price per session/hour
        teacher_id (int): Foreign key to the teacher's user ID
        location (str, optional): Physical location for in-person classes
        class_type (ClassType): Type of class (IN_PERSON/ONLINE)
        willing_to_travel (bool): Whether teacher will travel to student
        travel_radius (float, optional): Maximum distance teacher will travel (in km)
        teacher (User): Relationship to the teacher's user profile
        slots (List[Slot]): Available time slots for this class
    """
    __tablename__ = "classes"

    # Basic class information
    title = Column(String, index=True)
    description = Column(Text)
    category = Column(Enum(ClassCategory))
    price = Column(Float)

    # Teacher and location information
    teacher_id = Column(Integer, ForeignKey("users.id"))
    location = Column(String, nullable=True)
    class_type = Column(Enum(ClassType), default=ClassType.IN_PERSON)
    willing_to_travel = Column(Boolean, default=False)
    travel_radius = Column(Float, nullable=True)

    # Relationships
    teacher = relationship("User", back_populates="classes")
    slots = relationship("Slot", back_populates="class_", cascade="all, delete-orphan")