# app/repositories/slot.py
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.models.slot import Slot
from app.repository.base import BaseRepository
from app.schemas.slot import SlotCreate, SlotUpdate


class SlotRepository(BaseRepository[Slot, SlotCreate, SlotUpdate]):
    def get_by_class(self, db: Session, *, class_id: int) -> List[Slot]:
        return db.query(Slot).filter(Slot.class_id == class_id).all()

    def get_available_slots(self, db: Session, *, class_id: int) -> List[Slot]:
        return db.query(Slot).filter(
            and_(
                Slot.class_id == class_id,
                Slot.is_available == True,
                Slot.start_time > datetime.utcnow()
            )
        ).all()

    def check_slot_overlap(
            self,
            db: Session,
            *,
            teacher_id: int,
            start_time: datetime,
            end_time: datetime,
            slot_id: Optional[int] = None
    ) -> bool:
        """Check if a slot overlaps with existing slots for the same teacher"""
        query = db.query(Slot).join(Slot.class_).filter(
            and_(
                Slot.class_.teacher_id == teacher_id,
                or_(
                    and_(Slot.start_time <= start_time, Slot.end_time > start_time),
                    and_(Slot.start_time < end_time, Slot.end_time >= end_time),
                    and_(Slot.start_time >= start_time, Slot.end_time <= end_time)
                )
            )
        )

        if slot_id:
            query = query.filter(Slot.id != slot_id)

        return db.query(query.exists()).scalar()


slot_repository = SlotRepository(Slot)