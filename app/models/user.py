# app/models/user.py
"""
User model module for the QuieroAprender application.

This module defines the User model which represents both students and teachers
in the system. It includes authentication fields, profile information,
and relationships to classes and bookings.
"""

from sqlalchemy import Boolean, Column, String, Enum
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
from app.models.enums import UserRole


class User(BaseModel):
    """
    User model representing both students and teachers in the system.

    This model stores user authentication details, personal information,
    and maintains relationships with classes (for teachers) and bookings
    (for students).

    Attributes:
        email (str): Unique email address used for authentication
        hashed_password (str): Securely hashed password
        first_name (str): User's first name
        last_name (str): User's last name
        role (UserRole): User's role (STUDENT/TEACHER)
        is_active (bool): Whether the user account is active
        bio (str, optional): User's biography or description
        profile_picture (str, optional): URL to user's profile picture
        address (str, optional): User's street address
        city (str, optional): User's city of residence
        country (str, optional): User's country of residence
        classes (List[Class]): Classes taught by the user (if teacher)
        bookings (List[Booking]): Class bookings made by the user (if student)
    """
    __tablename__ = "users"

    # Authentication fields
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
        """
        Get the user's full name by combining first and last name.

        Returns:
            str: The user's full name in the format 'first_name last_name'
        """
        return f"{self.first_name} {self.last_name}"