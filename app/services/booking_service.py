from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime

from app.repositories.booking_repository import BookingRepository
from app.repositories.class_repository import ClassRepository
from app.schemas.booking_schema import BookingCreate, BookingUpdate
from app.models.user import User
from app.models.booking_status import BookingStatus
from app.services.google_calendar_service import GoogleCalendarService

class BookingService:
    def __init__(self):
        self.booking_repository = BookingRepository()
        self.class_repository = ClassRepository()
        self.calendar_service = GoogleCalendarService()
        
    def get_bookings(self, db: Session, skip: int = 0, limit: int = 100, student_id: Optional[int] = None) -> List:
        return self.booking_repository.get_bookings(db, skip, limit, student_id)
        
    def get_booking(self, db: Session, booking_id: int) -> Optional[Any]:
        return self.booking_repository.get_booking(db, booking_id)
        
    def get_booking_with_details(self, db: Session, booking_id: int) -> Optional[Any]:
        return self.booking_repository.get_booking_with_details(db, booking_id)
        
    def create_booking(self, db: Session, booking_data: BookingCreate, student_id: int) -> Optional[Any]:
        # Create booking
        db_booking = self.booking_repository.create_booking(db, booking_data, student_id)
        
        if db_booking:
            # Get slot and class details
            slot = self.class_repository.get_slot(db, db_booking.slot_id)
            if slot and slot.calendar_event_id:
                # Get class details
                class_obj = self.class_repository.get_class(db, slot.class_id)
                
                # Get student details
                from app.models.user import User
                student = db.query(User).filter(User.id == student_id).first()
                
                if class_obj and student and student.email:
                    # Update calendar event to add student as attendee
                    self.calendar_service.update_event(
                        event_id=slot.calendar_event_id,
                        attendees=[{"email": student.email}]
                    )
                    
        return db_booking
        
    def update_booking(self, db: Session, booking_id: int, booking_data: BookingUpdate) -> Optional[Any]:
        # Update booking
        db_booking = self.booking_repository.update_booking(db, booking_id, booking_data)
        
        if db_booking:
            # Get slot and class details
            slot = self.class_repository.get_slot(db, db_booking.slot_id)
            
            # If booking is cancelled, update calendar event
            if booking_data.status == BookingStatus.CANCELLED and slot and slot.calendar_event_id:
                # Get student details
                student = db.query(User).filter_by(id=db_booking.student_id).first()
                
                if student and student.email:
                    # Get current event
                    event = self.calendar_service.get_event(slot.calendar_event_id)
                    
                    if event and "attendees" in event:
                        # Remove student from attendees
                        attendees = [
                            attendee for attendee in event["attendees"] 
                            if attendee.get("email") != student.email
                        ]
                        
                        # Update calendar event
                        self.calendar_service.update_event(
                            event_id=slot.calendar_event_id,
                            attendees=attendees
                        )
                        
        return db_booking
        
    def delete_booking(self, db: Session, booking_id: int) -> bool:
        # Get booking details before deletion
        booking = self.booking_repository.get_booking(db, booking_id)
        
        if booking:
            # Get slot and class details
            slot = self.class_repository.get_slot(db, booking.slot_id)
            
            # Delete booking
            result = self.booking_repository.delete_booking(db, booking_id)
            
            # Update calendar event
            if result and slot and slot.calendar_event_id:
                # Get student details
                from app.models.user import User
                student = db.query(User).filter(User.id == booking.student_id).first()
                
                if student and student.email:
                    # Get current event
                    event = self.calendar_service.get_event(slot.calendar_event_id)
                    
                    if event and "attendees" in event:
                        # Remove student from attendees
                        attendees = [
                            attendee for attendee in event["attendees"] 
                            if attendee.get("email") != student.email
                        ]
                        
                        # Update calendar event
                        self.calendar_service.update_event(
                            event_id=slot.calendar_event_id,
                            attendees=attendees
                        )
                        
            return result
            
        return False
        
    def get_student_bookings(self, db: Session, student_id: int, status: Optional[BookingStatus] = None) -> List:
        return self.booking_repository.get_student_bookings(db, student_id, status)
        
    def get_teacher_bookings(self, db: Session, teacher_id: int, status: Optional[BookingStatus] = None) -> List:
        return self.booking_repository.get_teacher_bookings(db, teacher_id, status)
