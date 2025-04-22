# app/models/__init__.py
"""
Models package for the QuieroAprender application.

This package contains all the SQLAlchemy models that define the database
structure of the application. It exports:

Database Components:
    - Base: SQLAlchemy declarative base
    - BaseModel: Abstract base model with common fields

Enumerations:
    - UserRole: User role types (admin/teacher/student)
    - ClassCategory: Available class categories
    - ClassType: Class delivery methods
    - BookingStatus: Booking lifecycle states

Models:
    - User: User account and profile information
    - Class: Educational class offerings
    - Slot: Available time slots for classes
    - Booking: Class reservations by students
"""

from app.models.base import Base, BaseModel
from app.models.enums import UserRole, ClassCategory, ClassType, BookingStatus
from app.models.user import User
from app.models.class_ import Class
from app.models.slot import Slot
from app.models.booking import Booking

__all__ = [
    "Base",
    "BaseModel",
    "UserRole",
    "ClassCategory",
    "ClassType",
    "BookingStatus",
    "User",
    "Class",
    "Slot",
    "Booking",
]