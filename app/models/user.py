# app/models/user.py
from sqlalchemy import Boolean, Column, String, Enum
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
from app.models.enums import UserRole


class User(BaseModel):
    __tablename__ = "users"

    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    first_name = Column(String)
    last_name = Column(String)
    role = Column(Enum(UserRole), default=UserRole.STUDENT)
    is_active = Column(Boolean, default=True)

    # Profile fields
    bio = Column(String, nullable=True)
    profile_picture = Column(String, nullable=True)

    # Location fields
    address = Column(String, nullable=True)
    city = Column(String, nullable=True)
    country = Column(String, nullable=True)

    # Relationships
    classes = relationship("Class", back_populates="teacher")
    bookings = relationship("Booking", back_populates="student")

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"