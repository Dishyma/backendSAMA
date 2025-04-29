from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from datetime import datetime

from app.models.booking import Booking
from app.models.class_slot import ClassSlot
from app.models.booking_status import BookingStatus
from app.schemas.booking_schema import BookingCreate, BookingUpdate


class BookingRepository:
    @staticmethod
    def get_bookings(db: Session, skip: int = 0, limit: int = 100, student_id: Optional[int] = None) -> List[Booking]:
        query = db.query(Booking)
        
        if student_id:
            query = query.filter(Booking.student_id == student_id)
            
        return query.offset(skip).limit(limit).all()

    @staticmethod
    def get_booking(db: Session, booking_id: int) -> Optional[Booking]:
        return db.query(Booking).filter(Booking.id == booking_id).first()

    @staticmethod
    def get_booking_with_details(db: Session, booking_id: int) -> Optional[Booking]:
        return db.query(Booking).options(
            joinedload(Booking.slot),
            joinedload(Booking.student)
        ).filter(Booking.id == booking_id).first()

    @staticmethod
    def create_booking(db: Session, booking_data: BookingCreate, student_id: int) -> Optional[Booking]:
        # Check if slot exists and is available
        slot = db.query(ClassSlot).filter(ClassSlot.id == booking_data.slot_id).first()
        if not slot or not slot.is_available:
            return None
        
        # Create booking
        db_booking = Booking(**booking_data.dict(), student_id=student_id)
        db.add(db_booking)
        
        # Update slot availability
        slot.is_available = False
        
        db.commit()
        db.refresh(db_booking)
        return db_booking

    @staticmethod
    def update_booking(db: Session, booking_id: int, booking_data: BookingUpdate) -> Optional[Booking]:
        db_booking = db.query(Booking).filter(Booking.id == booking_id).first()
        if not db_booking:
            return None
        
        for key, value in booking_data.dict(exclude_unset=True).items():
            setattr(db_booking, key, value)
        
        # If booking is cancelled, make the slot available again
        if booking_data.status == BookingStatus.CANCELLED:
            slot = db.query(ClassSlot).filter(ClassSlot.id == db_booking.slot_id).first()
            if slot:
                slot.is_available = True
        
        db.commit()
        db.refresh(db_booking)
        return db_booking

    @staticmethod
    def delete_booking(db: Session, booking_id: int) -> bool:
        db_booking = db.query(Booking).filter(Booking.id == booking_id).first()
        if not db_booking:
            return False
        
        # Make the slot available again
        slot = db.query(ClassSlot).filter(ClassSlot.id == db_booking.slot_id).first()
        if slot:
            slot.is_available = True
        
        db.delete(db_booking)
        db.commit()
        return True

    @staticmethod
    def get_student_bookings(db: Session, student_id: int, status: Optional[BookingStatus] = None) -> List[Booking]:
        query = db.query(Booking).filter(Booking.student_id == student_id)
        
        if status:
            query = query.filter(Booking.status == status)
            
        return query.all()

    @staticmethod
    def get_slot_bookings(db: Session, slot_id: int) -> List[Booking]:
        return db.query(Booking).filter(Booking.slot_id == slot_id).all()

    @staticmethod
    def get_teacher_bookings(db: Session, teacher_id: int, status: Optional[BookingStatus] = None) -> List[Booking]:
        """Get all bookings for classes taught by a specific teacher"""
        query = db.query(Booking).join(
            ClassSlot, Booking.slot_id == ClassSlot.id
        ).join(
            "class_obj"  # This joins to the Class model through the relationship name in ClassSlot
        ).filter(
            ClassSlot.class_obj.has(teacher_id=teacher_id)
        )
        
        if status:
            query = query.filter(Booking.status == status)
            
        return query.all()
