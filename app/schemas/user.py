from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field

from app.models.user import UserRole


# Schema for role
class RoleBase(BaseModel):
    name: str
    description: Optional[str] = None


class RoleCreate(RoleBase):
    pass


class RoleUpdate(RoleBase):
    name: Optional[str] = None


class Role(RoleBase):
    id: int

    class Config:
        from_attributes = True


# Base schema for user
class UserBase(BaseModel):
    email: EmailStr
    first_name: str
    last_name: str
    # Reemplazamos role por roles
    # role: UserRole
    bio: Optional[str] = None
    profile_picture: Optional[str] = None
    address: Optional[str] = None
    
    # Campos de ubicación mejorados
    country_code: Optional[str] = None
    country_name: Optional[str] = None
    state_code: Optional[str] = None
    state_name: Optional[str] = None
    city_name: Optional[str] = None
    city_id: Optional[int] = None
    
    # Mantener estos campos para compatibilidad con código existente
    city: Optional[str] = None
    country: Optional[str] = None


# Schema for creating a user
class UserCreate(UserBase):
    password: str
    # Lista de nombres de roles (opcional)
    roles: Optional[List[str]] = Field(default=None, description="Lista de nombres de roles para asignar al usuario")


# Schema for updating a user
class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    is_active: Optional[bool] = None
    bio: Optional[str] = None
    profile_picture: Optional[str] = None
    address: Optional[str] = None
    # Lista de nombres de roles (opcional)
    roles: Optional[List[str]] = None
    
    # Campos de ubicación mejorados
    country_code: Optional[str] = None
    country_name: Optional[str] = None
    state_code: Optional[str] = None
    state_name: Optional[str] = None
    city_name: Optional[str] = None
    city_id: Optional[int] = None
    
    # Mantener estos campos para compatibilidad con código existente
    city: Optional[str] = None
    country: Optional[str] = None
    password: Optional[str] = None


# Schema for user response
class UserInDBBase(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime
    is_active: bool = False
    profile_completed: bool = False
    # Incluir los roles del usuario en la respuesta
    roles: List[Role] = []

    class Config:
        from_attributes = True


# Schema for reading user data
class User(UserInDBBase):
    pass


# Schema for public user information (used in general listings)
class UserPublicInfo(BaseModel):
    id: int
    first_name: str
    last_name: str
    bio: Optional[str] = None
    profile_picture: Optional[str] = None
    country_name: Optional[str] = None
    city_name: Optional[str] = None
    
    class Config:
        from_attributes = True


# Schema for public teacher information (used in class listings)
class TeacherPublicInfo(UserPublicInfo):
    pass


# Schema for storing user in DB (with password)
class UserInDB(UserInDBBase):
    hashed_password: str


# Schema for token
class Token(BaseModel):
    access_token: str
    token_type: str


# Schema for token payload
class TokenPayload(BaseModel):
    sub: Optional[str] = None