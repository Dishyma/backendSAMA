# app/repositories/booking.py
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.models.booking import Booking
from app.models.slot import Slot
from app.repository.base import BaseRepository
from app.schemas.booking import BookingCreate, BookingUpdate


class BookingRepository(BaseRepository[Booking, BookingCreate, BookingUpdate]):
    def get_by_student(self, db: Session, *, student_id: int) -> List[Booking]:
        return db.query(Booking).filter(Booking.student_id == student_id).all()

    def get_by_slot(self, db: Session, *, slot_id: int) -> Optional[Booking]:
        return db.query(Booking).filter(Booking.slot_id == slot_id).first()

    def check_student_booking_overlap(
            self,
            db: Session,
            *,
            student_id: int,
            start_time: datetime,
            end_time: datetime
    ) -> bool:
        """Check if a student has overlapping bookings"""
        return db.query(
            db.query(Booking)
            .join(Slot)
            .filter(
                and_(
                    Booking.student_id == student_id,
                    Booking.status == "confirmed",
                    or_(
                        and_(Slot.start_time <= start_time, Slot.end_time > start_time),
                        and_(Slot.start_time < end_time, Slot.end_time >= end_time),
                        and_(Slot.start_time >= start_time, Slot.end_time <= end_time)
                    )
                )
            )
            .exists()
        ).scalar()


booking_repository = BookingRepository(Booking)