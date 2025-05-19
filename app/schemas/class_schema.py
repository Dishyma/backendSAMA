from datetime import datetime
from typing import Optional, List, Union, Dict, Any
from pydantic import BaseModel, Field, validator
from app.models.class_category import ClassCategory
from app.models.class_type import ClassType
from app.schemas.user import User, TeacherPublicInfo
from app.models.user import User as UserModel

# Base schema for class slot
class ClassSlotBase(BaseModel):
    start_time: datetime
    end_time: datetime
    is_available: bool = True
    
    @validator('end_time')
    def end_time_after_start_time(cls, v, values):
        if 'start_time' in values and v <= values['start_time']:
            raise ValueError('end_time must be after start_time')
        return v

# Schema for creating a class slot
class ClassSlotCreate(ClassSlotBase):
    class_id: Optional[int] = None

# Schema for bulk creating class slots
class ClassSlotBulkCreate(BaseModel):
    slots: List[ClassSlotBase]

# Schema for updating a class slot
class ClassSlotUpdate(BaseModel):
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    is_available: Optional[bool] = None
    calendar_event_id: Optional[str] = None

# Schema for class slot response
class ClassSlot(ClassSlotBase):
    id: int
    class_id: int
    calendar_event_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    booking_id: Optional[int] = None  # Added booking_id field

    class Config:
        from_attributes = True

# Schema for booking info
class BookingInfo(BaseModel):
    id: int
    slot_id: int
    student_id: int
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Schema for class slot with booking info
class ClassSlotWithBooking(ClassSlot):
    booking: Optional[BookingInfo] = None
    
    class Config:
        from_attributes = True

# Base schema for class
class ClassBase(BaseModel):
    title: str
    description: Optional[str] = None
    category: ClassCategory
    price: float
    location: Optional[str] = None
    class_type: ClassType
    willing_to_travel: bool = False
    travel_radius: Optional[float] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    
    # Campos para clases virtuales
    is_virtual: bool = False
    virtual_meeting_url: Optional[str] = None
    virtual_platform: Optional[str] = None
    virtual_instructions: Optional[str] = None
    
    # Imágenes de la clase (máximo 5)
    images: List[str] = []
    
    @validator('is_virtual', always=True)
    def validate_is_virtual(cls, v, values):
        class_type = values.get('class_type')
        
        # Si el tipo de clase es virtual, establecer is_virtual a True
        if class_type and isinstance(class_type, ClassType) and 'VIRTUAL' in class_type.name:
            return True
        
        return v
        
    @validator('virtual_platform', always=True)
    def validate_virtual_platform(cls, v, values):
        class_type = values.get('class_type')
        is_virtual = values.get('is_virtual', False)
        
        # Si es una clase virtual y no se especificó plataforma, usar Zoom por defecto
        if (class_type and isinstance(class_type, ClassType) and 'VIRTUAL' in class_type.name) or is_virtual:
            if not v:
                return 'Zoom'
        
        return v
    
    @validator('images')
    def validate_images(cls, v):
        # Validar que no haya más de 5 imágenes
        if len(v) > 5:
            raise ValueError('Una clase no puede tener más de 5 imágenes')
        return v

# Schema for creating a class
class ClassCreate(ClassBase):
    pass

# Schema for updating a class
class ClassUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[ClassCategory] = None
    price: Optional[float] = None
    location: Optional[str] = None
    class_type: Optional[ClassType] = None
    willing_to_travel: Optional[bool] = None
    travel_radius: Optional[float] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    is_virtual: Optional[bool] = None
    virtual_meeting_url: Optional[str] = None
    virtual_platform: Optional[str] = None
    virtual_instructions: Optional[str] = None
    images: Optional[List[str]] = None

# Schema for class response
class Class(ClassBase):
    id: int
    teacher_id: int
    created_at: datetime
    updated_at: datetime
    teacher: Optional[TeacherPublicInfo] = None
    slots: List[ClassSlot] = []
    average_rating: Optional[float] = 0.0  # Calificación promedio (1-5 estrellas)
    total_reviews: Optional[int] = 0       # Total de reviews recibidas

    class Config:
        from_attributes = True

# Schema for class with slots
class ClassWithSlots(Class):
    slots: List[ClassSlot] = []

# Schema for class with booked slots
class ClassWithBookedSlots(BaseModel):
    class_obj: Class
    booked_slots: List[ClassSlot] = []
    
    class Config:
        from_attributes = True

# Schema for Google Maps location
class GoogleMapsLocation(BaseModel):
    address: str
    latitude: float
    longitude: float
    place_id: Optional[str] = None
