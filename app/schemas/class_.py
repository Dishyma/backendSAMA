# app/schemas/class_.py
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from app.models import ClassCategory, ClassType


class ClassBase(BaseModel):
    title: str
    description: str
    category: ClassCategory
    price: float
    location: Optional[str] = None
    class_type: ClassType
    willing_to_travel: bool = False
    travel_radius: Optional[float] = None


class ClassCreate(ClassBase):
    pass


class ClassUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[ClassCategory] = None
    price: Optional[float] = None
    location: Optional[str] = None
    class_type: Optional[ClassType] = None
    willing_to_travel: Optional[bool] = None
    travel_radius: Optional[float] = None


class ClassInDBBase(ClassBase):
    id: int
    teacher_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class Class(ClassInDBBase):
    pass