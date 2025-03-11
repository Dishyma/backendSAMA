# app/repositories/class_.py
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.models.class_ import Class
from app.models.enums import ClassCategory
from app.repository.base import BaseRepository
from app.schemas.class_ import ClassCreate, ClassUpdate


class ClassRepository(BaseRepository[Class, ClassCreate, ClassUpdate]):
    def get_by_teacher(self, db: Session, *, teacher_id: int) -> List[Class]:
        return db.query(Class).filter(Class.teacher_id == teacher_id).all()

    def search_classes(
            self,
            db: Session,
            *,
            category: Optional[ClassCategory] = None,
            location: Optional[str] = None,
            skip: int = 0,
            limit: int = 100
    ) -> List[Class]:
        query = db.query(Class)

        if category:
            query = query.filter(Class.category == category)

        if location:
            query = query.filter(Class.location.ilike(f"%{location}%"))

        return query.offset(skip).limit(limit).all()


class_repository = ClassRepository(Class)