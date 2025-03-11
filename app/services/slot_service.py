# app/services/slot_service.py
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session

from app.models.class_ import Class
from app.models.slot import Slot
from app.models.user import User
from app.repository.slot import slot_repository
from app.schemas.slot import SlotCreate, SlotUpdate, Slot as SlotSchema


class SlotService:
    def create_slot(
            self, db: Session, obj_in: SlotCreate, current_user: User
    ) -> Slot:
        # Check if the class belongs to the teacher
        class_obj = db.query(Class).filter(Class.id == obj_in.class_id).first()
        if not class_obj:
            raise ValueError("Class not found")
        if class_obj.teacher_id != current_user.id:
            raise ValueError("Not enough permissions")

        # Check for overlapping slots
        if slot_repository.check_slot_overlap(
                db=db,
                teacher_id=current_user.id,
                start_time=obj_in.start_time,
                end_time=obj_in.end_time
        ):
            raise ValueError("Slot overlaps with existing slots")

        return slot_repository.create(db=db, obj_in=obj_in)

    def update_slot(
            self, db: Session, *, db_obj: Slot, obj_in: SlotUpdate, current_user: User
    ) -> Slot:
        # Check if the class belongs to the teacher
        if db_obj.class_.teacher_id != current_user.id:
            raise ValueError("Not enough permissions")

        # Check for overlapping slots if times are being updated
        if obj_in.start_time or obj_in.end_time:
            start_time = obj_in.start_time or db_obj.start_time
            end_time = obj_in.end_time or db_obj.end_time

            if slot_repository.check_slot_overlap(
                    db=db,
                    teacher_id=current_user.id,
                    start_time=start_time,
                    end_time=end_time,
                    slot_id=db_obj.id
            ):
                raise ValueError("Slot overlaps with existing slots")

        return slot_repository.update(db=db, db_obj=db_obj, obj_in=obj_in)

    def get_slot(self, db: Session, id: int) -> Optional[Slot]:
        return slot_repository.get(db=db, id=id)

    def get_slots_by_class(self, db: Session, class_id: int) -> List[Slot]:
        return slot_repository.get_by_class(db=db, class_id=class_id)

    def get_available_slots(self, db: Session, class_id: int) -> List[Slot]:
        return slot_repository.get_available_slots(db=db, class_id=class_id)

    def delete_slot(self, db: Session, *, id: int, current_user: User) -> Slot:
        slot_obj = self.get_slot(db=db, id=id)
        if not slot_obj:
            raise ValueError("Slot not found")
        if slot_obj.class_.teacher_id != current_user.id:
            raise ValueError("Not enough permissions")
        return slot_repository.remove(db=db, id=id)


slot_service = SlotService()