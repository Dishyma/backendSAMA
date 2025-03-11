# app/services/class_service.py
from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.class_ import Class
from app.models.enums import ClassCategory
from app.models.user import User
from app.repository.class_ import class_repository



from app.schemas.class_ import ClassCreate, ClassUpdate, Class as ClassSchema


class ClassService:
    def create_class(self, db: Session, obj_in: ClassCreate, teacher: User) -> Class:
        return class_repository.create(db=db, obj_in=obj_in, teacher_id=teacher.id)

    def update_class(
            self, db: Session, *, db_obj: Class, obj_in: ClassUpdate, current_user: User
    ) -> Class:
        if db_obj.teacher_id != current_user.id:
            raise ValueError("Not enough permissions")
        return class_repository.update(db=db, db_obj=db_obj, obj_in=obj_in)

    def get_class(self, db: Session, id: int) -> Optional[Class]:
        return class_repository.get(db=db, id=id)

    def get_classes_by_teacher(self, db: Session, teacher_id: int) -> List[Class]:
        return class_repository.get_by_teacher(db=db, teacher_id=teacher_id)

    def search_classes(
            self,
            db: Session,
            *,
            category: Optional[ClassCategory] = None,
            location: Optional[str] = None,
            skip: int = 0,
            limit: int = 100
    ) -> List[Class]:
        return class_repository.search_classes(
            db=db, category=category, location=location, skip=skip, limit=limit
        )

    def delete_class(self, db: Session, *, id: int, current_user: User) -> Class:
        class_obj = self.get_class(db=db, id=id)
        if not class_obj:
            raise ValueError("Class not found")
        if class_obj.teacher_id != current_user.id:
            raise ValueError("Not enough permissions")
        return class_repository.remove(db=db, id=id)


class_service = ClassService()