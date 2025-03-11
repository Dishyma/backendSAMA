# app/schemas/slot.py
from typing import Optional
from pydantic import BaseModel
from datetime import datetime


class SlotBase(BaseModel):
    class_id: int
    start_time: datetime
    end_time: datetime
    is_available: bool = True


class SlotCreate(SlotBase):
    pass


class SlotUpdate(BaseModel):
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    is_available: Optional[bool] = None


class SlotInDBBase(SlotBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class Slot(SlotInDBBase):
    pass