# app/models/enums.py
import enum

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    TEACHER = "teacher"
    STUDENT = "student"

class ClassCategory(str, enum.Enum):
    DANCE = "dance"
    YOGA = "yoga"
    MUSIC = "music"
    ART = "art"
    LANGUAGE = "language"
    ACADEMIC = "academic"
    SPORTS = "sports"
    OTHER = "other"

class ClassType(str, enum.Enum):
    ONLINE = "online"
    IN_PERSON = "in_person"
    BOTH = "both"

class BookingStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"