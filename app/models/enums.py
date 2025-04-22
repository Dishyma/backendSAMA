# app/models/enums.py
"""
Enumeration types module for the QuieroAprender application.

This module defines all the enumeration types used throughout the application
to ensure consistency in status values, categories, and types. All enums
inherit from str to ensure they can be easily serialized to JSON.
"""

import enum


class UserRole(str, enum.Enum):
    """
    Enumeration of possible user roles in the system.

    Values:
        ADMIN: System administrator with full access
        TEACHER: User who can create and manage classes
        STUDENT: User who can book and attend classes
    """
    ADMIN = "admin"
    TEACHER = "teacher"
    STUDENT = "student"


class ClassCategory(str, enum.Enum):
    """
    Enumeration of available class categories.

    These categories help organize and filter classes by subject area.
    New categories should be added here as the platform expands.
    """
    DANCE = "dance"
    YOGA = "yoga"
    MUSIC = "music"
    ART = "art"
    LANGUAGE = "language"
    ACADEMIC = "academic"
    SPORTS = "sports"
    OTHER = "other"


class ClassType(str, enum.Enum):
    """
    Enumeration of possible class delivery methods.

    Values:
        ONLINE: Class is conducted virtually
        IN_PERSON: Class is conducted face-to-face
        BOTH: Class can be conducted either online or in-person
    """
    ONLINE = "online"
    IN_PERSON = "in_person"
    BOTH = "both"


class BookingStatus(str, enum.Enum):
    """
    Enumeration of possible booking states.

    Represents the lifecycle of a booking from creation to completion:
        PENDING: Initial state when booking is created
        CONFIRMED: Booking has been accepted by the teacher
        CANCELLED: Booking has been cancelled by either party
        COMPLETED: Class has been conducted successfully
    """
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"