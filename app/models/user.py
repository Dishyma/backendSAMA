from datetime import datetime
from sqlalchemy import Boolean, Column, String, Integer, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.models.role import user_roles

# Mantenemos el enum para compatibilidad con código existente
import enum
class UserRole(str, enum.Enum):
    ADMIN = "admin"
    TEACHER = "teacher"
    STUDENT = "student"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    # Eliminamos el campo role y agregamos la relación con roles
    # role = Column(Enum(UserRole), nullable=False)
    is_active = Column(Boolean, default=True)
    bio = Column(String, nullable=True)
    profile_picture = Column(String, nullable=True)
    address = Column(String, nullable=True)
    
    # Datos de ubicación mejorados
    country_code = Column(String(2), nullable=True, comment="ISO2 country code")
    country_name = Column(String, nullable=True)
    state_code = Column(String, nullable=True)
    state_name = Column(String, nullable=True)
    city_name = Column(String, nullable=True)
    city_id = Column(Integer, nullable=True)
    
    # Mantener estos campos para compatibilidad con código existente
    city = Column(String, nullable=True)
    country = Column(String, nullable=True)
    
    # Campo para indicar si el perfil está completo
    profile_completed = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    roles = relationship("Role", secondary=user_roles, back_populates="users")
    classes = relationship("Class", back_populates="teacher")
    bookings = relationship("Booking", back_populates="student")
    reviews = relationship("Review", back_populates="user")