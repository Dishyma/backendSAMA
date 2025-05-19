from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, validator


class ReviewBase(BaseModel):
    rating: float = Field(..., ge=1.0, le=5.0, description="Rating en estrellas (1-5)")
    comment: Optional[str] = Field(None, description="Comentario sobre la clase")


class ReviewCreate(ReviewBase):
    class_id: int = Field(..., description="ID de la clase que se está reseñando")


class ReviewResponse(ReviewBase):
    id: int
    class_id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class ReviewsByClass(BaseModel):
    class_id: int
    average_rating: float
    total_reviews: int
    reviews: List[ReviewResponse]

    class Config:
        orm_mode = True


class ReviewUpdate(BaseModel):
    rating: Optional[float] = Field(None, ge=1.0, le=5.0, description="Rating en estrellas (1-5)")
    comment: Optional[str] = None

    @validator('rating')
    def rating_required_if_no_comment(cls, v, values):
        if v is None and 'comment' not in values:
            raise ValueError('Al menos se debe proporcionar rating o comentario')
        return v
