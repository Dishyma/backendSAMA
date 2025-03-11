# app/services/booking_service.py
from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.slot import  Slot
from app.models.user import User
from app.repository.booking import booking_repository
from app.repository.slot import slot_repository
from app.schemas.booking import BookingCreate, BookingUpdate, Booking as BookingSchema


class BookingService:
    def book_slot(
            self, db: Session, slot_id: int, student: User
    ) -> Booking:
        # Check if the slot exists and is available
        slot = slot_repository.get(db=db, id=slot_id)
        if not slot:
            raise ValueError("Slot not found")
        if not slot.is_available:
            raise ValueError("Slot is not available")

        # Check if the student has overlapping bookings
        if booking_repository.check_student_booking_overlap(
                db=db,
                student_id=student.id,
                start_time=slot.start_time,
                end_time=slot.end_time
        ):
            raise ValueError("You have overlapping bookings")

        # Create the booking
        booking_in = BookingCreate(slot_id=slot_id)
        booking = booking_repository.create(db=db, obj_in=booking_in)
        booking.student_id = student.id

        # Update the slot availability
        slot.is_available = False

        db.add(booking)
        db.add(slot)
        db.commit()
        db.refresh(booking)

        return booking

    def cancel_booking(
            self, db: Session, id: int, current_user: User
    ) -> Booking:
        booking = booking_repository.get(db=db, id=id)
        if not booking:
            raise ValueError("Booking not found")

        # Only the student who made the booking can cancel it
        if booking.student_id != current_user.id:
            raise ValueError("Not enough permissions")

        # Update booking status
        booking.status = "cancelled"

        # Make the slot available again
        slot = slot_repository.get(db=db, id=booking.slot_id)
        slot.is_available = True

        db.add(booking)
        db.add(slot)
        db.commit()
        db.refresh(booking)

        return booking

    def get_student_bookings(self, db: Session, student_id: int) -> List[Booking]:
        return booking_repository.get_by_student(db=db, student_id=student_id)


booking_service = BookingService()