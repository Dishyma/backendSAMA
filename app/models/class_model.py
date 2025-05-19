from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Boolean, Float, Enum, Text, ARRAY
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.models.class_category import ClassCategory
from app.models.class_type import ClassType

class Class(Base):
    __tablename__ = "classes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    category = Column(Enum(ClassCategory), nullable=False)
    price = Column(Float, nullable=False)
    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    location = Column(String, nullable=True)
    class_type = Column(Enum(ClassType), nullable=False)
    willing_to_travel = Column(Boolean, default=False)
    travel_radius = Column(Float, nullable=True)  # in kilometers
    
    # Coordinates for Google Maps
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    
    # Campos para clases virtuales
    is_virtual = Column(Boolean, default=False)
    virtual_meeting_url = Column(String, nullable=True)
    virtual_platform = Column(String, nullable=True)  # Zoom, Google Meet, Microsoft Teams, etc.
    virtual_instructions = Column(Text, nullable=True)  # Instrucciones adicionales para la clase virtual
    
    # Imágenes de la clase (máximo 5)
    images = Column(ARRAY(String), default=[])
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    teacher = relationship("User", back_populates="classes")
    slots = relationship("ClassSlot", back_populates="class_obj", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="class_obj", cascade="all, delete-orphan")
