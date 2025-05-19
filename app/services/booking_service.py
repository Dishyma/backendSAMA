from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime

from app.repositories.booking_repository import BookingRepository
from app.repositories.class_repository import ClassRepository
from app.schemas.booking_schema import BookingCreate, BookingUpdate
from app.models.user import User
from app.models.booking_status import BookingStatus
from app.services.google_calendar_service import GoogleCalendarService
from app.core.email import send_booking_cancellation_email, send_booking_confirmation_email

class BookingService:
    def __init__(self):
        self.booking_repository = BookingRepository()
        self.class_repository = ClassRepository()
        self.calendar_service = GoogleCalendarService()
        
    def _send_email_async(self, email_func, **kwargs):
        """Método auxiliar para ejecutar funciones de correo asíncronas en un contexto sincrónico"""
        import asyncio
        
        async def run_async():
            try:
                await email_func(**kwargs)
            except Exception as e:
                print(f"Error al enviar correo electrónico: {e}")
        
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(run_async())
            loop.close()
        except Exception as e:
            print(f"Error en el envío asíncrono de correo: {e}")
        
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
            class_obj = None
            teacher = None
            
            if slot:
                # Get class details
                class_obj = self.class_repository.get_class(db, slot.class_id)
                
                # Get teacher details if class exists
                if class_obj:
                    teacher = db.query(User).filter(User.id == class_obj.teacher_id).first()
            
            # Get student details
            student = db.query(User).filter(User.id == student_id).first()
            
            # Update calendar event if available
            if slot and slot.calendar_event_id and student and student.email:
                try:
                    # Update calendar event to add student as attendee
                    self.calendar_service.update_event(
                        event_id=slot.calendar_event_id,
                        attendees=[{"email": student.email}]
                    )
                except Exception as e:
                    # Log error but continue with the booking process
                    print(f"Error al actualizar evento de calendario: {e}")
            
            # Send confirmation emails to both student and teacher
            if slot and class_obj and student and teacher:
                # Format date and time for email
                date_str = slot.start_time.strftime("%d/%m/%Y") if slot.start_time else "N/A"
                time_str = f"{slot.start_time.strftime('%H:%M')} - {slot.end_time.strftime('%H:%M')}" if slot.start_time and slot.end_time else "N/A"
                class_name = class_obj.title if class_obj else "N/A"
                
                # Get names for personalized emails
                student_name = f"{student.first_name} {student.last_name}" if student.first_name and student.last_name else student.email
                teacher_name = f"{teacher.first_name} {teacher.last_name}" if teacher.first_name and teacher.last_name else teacher.email
                
                # Send email to student
                if student.email:
                    try:
                        # Programar el envío del correo de forma asíncrona pero sin depender de asyncio.create_task
                        import threading
                        thread = threading.Thread(
                            target=lambda: self._send_email_async(
                                send_booking_confirmation_email,
                                email_to=student.email,
                                class_name=class_name,
                                date=date_str,
                                time=time_str,
                                recipient_type="student",
                                teacher_name=teacher_name
                            )
                        )
                        thread.daemon = True
                        thread.start()
                    except Exception as e:
                        print(f"Error al enviar correo de confirmación al estudiante: {e}")
                
                # Send email to teacher
                if teacher.email:
                    try:
                        # Programar el envío del correo de forma asíncrona pero sin depender de asyncio.create_task
                        import threading
                        thread = threading.Thread(
                            target=lambda: self._send_email_async(
                                send_booking_confirmation_email,
                                email_to=teacher.email,
                                class_name=class_name,
                                date=date_str,
                                time=time_str,
                                recipient_type="teacher",
                                student_name=student_name
                            )
                        )
                        thread.daemon = True
                        thread.start()
                    except Exception as e:
                        print(f"Error al enviar correo de confirmación al profesor: {e}")
                    
        return db_booking
        
    def update_booking(self, db: Session, booking_id: int, booking_data: BookingUpdate) -> Optional[Any]:
        # Update booking
        db_booking = self.booking_repository.update_booking(db, booking_id, booking_data)
        
        if db_booking:
            # Get slot and class details
            slot = self.class_repository.get_slot(db, db_booking.slot_id)
            
            # If booking is cancelled, update calendar event and send notification
            if booking_data.status == BookingStatus.CANCELLED and slot:
                # Get class details
                class_obj = self.class_repository.get_class(db, slot.class_id)
                
                # Get student details
                student = db.query(User).filter_by(id=db_booking.student_id).first()
                
                # Get teacher details
                teacher = None
                if class_obj:
                    teacher = db.query(User).filter_by(id=class_obj.teacher_id).first()
                
                # Format date and time for email
                date_str = slot.start_time.strftime("%d/%m/%Y") if slot.start_time else "N/A"
                time_str = f"{slot.start_time.strftime('%H:%M')} - {slot.end_time.strftime('%H:%M')}" if slot.start_time and slot.end_time else "N/A"
                class_name = class_obj.title if class_obj else "N/A"
                
                # Determine who cancelled the booking (for this update method, it could be either student or teacher)
                # We'll need to check who is making the request in the route handler
                # For now, we'll get this information from the request context or pass it as a parameter
                
                # Update calendar event
                if slot.calendar_event_id and student and student.email:
                    try:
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
                    except Exception as e:
                        # Log error but continue with the cancellation process
                        print(f"Error al actualizar evento de calendario: {e}")
                
                # Send cancellation emails
                # We need to determine who cancelled the booking
                # This will be passed from the route handler
                cancelled_by = getattr(booking_data, "cancelled_by", None)
                
                # If we know who cancelled
                if cancelled_by and student and teacher:
                    if cancelled_by == "student" and teacher.email:
                        # Student cancelled, notify teacher
                        try:
                            import threading
                            thread = threading.Thread(
                                target=lambda: self._send_email_async(
                                    send_booking_cancellation_email,
                                    email_to=teacher.email,
                                    class_name=class_name,
                                    date=date_str,
                                    time=time_str,
                                    cancelled_by="student"
                                )
                            )
                            thread.daemon = True
                            thread.start()
                        except Exception as e:
                            print(f"Error al enviar correo de cancelación al profesor: {e}")
                    elif cancelled_by == "teacher" and student.email:
                        # Teacher cancelled, notify student
                        try:
                            import threading
                            thread = threading.Thread(
                                target=lambda: self._send_email_async(
                                    send_booking_cancellation_email,
                                    email_to=student.email,
                                    class_name=class_name,
                                    date=date_str,
                                    time=time_str,
                                    cancelled_by="teacher"
                                )
                            )
                            thread.daemon = True
                            thread.start()
                        except Exception as e:
                            print(f"Error al enviar correo de cancelación al estudiante: {e}")
                        
        return db_booking
        
    def delete_booking(self, db: Session, booking_id: int, cancelled_by: str = None) -> bool:
        # Get booking details before deletion
        booking = self.booking_repository.get_booking(db, booking_id)
        
        if booking:
            # Get slot and class details
            slot = self.class_repository.get_slot(db, booking.slot_id)
            
            # Get class details
            class_obj = None
            if slot:
                class_obj = self.class_repository.get_class(db, slot.class_id)
            
            # Get student details
            student = db.query(User).filter(User.id == booking.student_id).first()
            
            # Get teacher details
            teacher = None
            if class_obj:
                teacher = db.query(User).filter(User.id == class_obj.teacher_id).first()
            
            # Format date and time for email
            date_str = slot.start_time.strftime("%d/%m/%Y") if slot and slot.start_time else "N/A"
            time_str = "N/A"
            if slot and slot.start_time and slot.end_time:
                time_str = f"{slot.start_time.strftime('%H:%M')} - {slot.end_time.strftime('%H:%M')}"
            class_name = class_obj.title if class_obj else "N/A"
            
            # Delete booking
            result = self.booking_repository.delete_booking(db, booking_id)
            
            # Update calendar event
            if result and slot and slot.calendar_event_id and student and student.email:
                try:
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
                except Exception as e:
                    # Log error but continue with the deletion process
                    print(f"Error al actualizar evento de calendario: {e}")
            
            # Send cancellation emails if we know who cancelled
            if result and cancelled_by and student and teacher:
                if cancelled_by == "student" and teacher.email:
                    # Student cancelled, notify teacher
                    try:
                        import threading
                        thread = threading.Thread(
                            target=lambda: self._send_email_async(
                                send_booking_cancellation_email,
                                email_to=teacher.email,
                                class_name=class_name,
                                date=date_str,
                                time=time_str,
                                cancelled_by="student"
                            )
                        )
                        thread.daemon = True
                        thread.start()
                    except Exception as e:
                        print(f"Error al enviar correo de cancelación al profesor: {e}")
                elif cancelled_by == "teacher" and student.email:
                    # Teacher cancelled, notify student
                    try:
                        import threading
                        thread = threading.Thread(
                            target=lambda: self._send_email_async(
                                send_booking_cancellation_email,
                                email_to=student.email,
                                class_name=class_name,
                                date=date_str,
                                time=time_str,
                                cancelled_by="teacher"
                            )
                        )
                        thread.daemon = True
                        thread.start()
                    except Exception as e:
                        print(f"Error al enviar correo de cancelación al estudiante: {e}")
                    
            return result
            
        return False
        
    def get_student_bookings(self, db: Session, student_id: int, status: Optional[BookingStatus] = None) -> List:
        return self.booking_repository.get_student_bookings(db, student_id, status)
        
    def get_teacher_bookings(self, db: Session, teacher_id: int, status: Optional[BookingStatus] = None) -> List:
        return self.booking_repository.get_teacher_bookings(db, teacher_id, status)
        
    def get_teacher_statistics(self, db: Session, teacher_id: int) -> Dict[str, Any]:
        """
        Obtiene estadísticas para un profesor específico, incluyendo:
        - Número total de estudiantes únicos en todas sus clases
        - Número total de clases
        - Número total de reservas
        - Número de reservas por estado
        
        Args:
            db: Sesión de base de datos
            teacher_id: ID del profesor
            
        Returns:
            Diccionario con las estadísticas
        """
        from sqlalchemy import func, distinct
        from app.models.class_model import Class
        from app.models.booking import Booking
        from app.models.class_slot import ClassSlot
        
        # Obtener todas las clases del profesor
        classes = db.query(Class).filter(Class.teacher_id == teacher_id).all()
        class_ids = [c.id for c in classes]
        
        # Si no hay clases, devolver estadísticas vacías
        if not class_ids:
            return {
                "total_students": 0,
                "total_classes": 0,
                "total_bookings": 0,
                "bookings_by_status": {}
            }
        
        # Obtener todos los slots de las clases del profesor
        slots = db.query(ClassSlot).filter(ClassSlot.class_id.in_(class_ids)).all()
        slot_ids = [s.id for s in slots]
        
        # Si no hay slots, devolver estadísticas con solo el número de clases
        if not slot_ids:
            return {
                "total_students": 0,
                "total_classes": len(classes),
                "total_bookings": 0,
                "bookings_by_status": {}
            }
        
        # Contar estudiantes únicos que han reservado clases con este profesor
        total_students = db.query(func.count(distinct(Booking.student_id))).filter(
            Booking.slot_id.in_(slot_ids)
        ).scalar() or 0
        
        # Contar reservas totales
        total_bookings = db.query(func.count(Booking.id)).filter(
            Booking.slot_id.in_(slot_ids)
        ).scalar() or 0
        
        # Contar reservas por estado
        bookings_by_status = {}
        for status in BookingStatus:
            count = db.query(func.count(Booking.id)).filter(
                Booking.slot_id.in_(slot_ids),
                Booking.status == status
            ).scalar() or 0
            bookings_by_status[status.name] = count
        
        return {
            "total_students": total_students,
            "total_classes": len(classes),
            "total_bookings": total_bookings,
            "bookings_by_status": bookings_by_status
        }
