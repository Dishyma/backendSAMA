from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Path
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.booking_status import BookingStatus
from app.models.class_slot import ClassSlot
from app.models.class_model import Class
from app.schemas.booking_schema import Booking, BookingCreate, BookingUpdate, BookingWithDetails
from app.services.booking_service import BookingService

router = APIRouter()
booking_service = BookingService()

@router.get("/teacher-stats", response_model=dict)
def get_teacher_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtener estadísticas para el profesor autenticado.
    
    Devuelve estadísticas sobre las clases del profesor, incluyendo:
    - Número total de estudiantes únicos
    - Número total de clases
    - Número total de reservas
    - Número de reservas por estado
    
    Requiere autenticación con rol de profesor.
    """
    # Verificar si el usuario tiene rol de profesor
    has_teacher_role = any(role.name == "teacher" for role in current_user.roles)
    if not has_teacher_role:
        raise HTTPException(status_code=403, detail="Solo los profesores pueden ver sus estadísticas")
    
    # Obtener estadísticas del servicio
    stats = booking_service.get_teacher_statistics(db, current_user.id)
    
    return stats

@router.get("/", response_model=List[Booking])
def get_bookings(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user)
):
    """
    Get all bookings.
    
    This endpoint is restricted to admin users only. Returns a paginated list of all bookings in the system.
    Requires admin role authentication.
    """
    # Check if user is admin
    is_admin = any(role.name == "admin" for role in current_user.roles)
    if not is_admin:
        raise HTTPException(status_code=403, detail="Only admins can view all bookings")
    
    return booking_service.get_bookings(db, skip, limit)

@router.get("/my-bookings", response_model=List[Booking])
def get_my_bookings(
    db: Session = Depends(get_db),
    status: Optional[BookingStatus] = None,
    current_user: User = Depends(get_current_user)
):
    """
    Get all bookings for the authenticated student.
    
    Returns a list of bookings made by the current authenticated user.
    Optional filtering by booking status is available.
    Requires student role authentication.
    """
    return booking_service.get_student_bookings(db, current_user.id, status)

@router.get("/my-class-bookings", response_model=List[Booking])
def get_my_class_bookings(
    db: Session = Depends(get_db),
    status: Optional[BookingStatus] = None,
    current_user: User = Depends(get_current_user)
):
    """
    Get all bookings for classes taught by the authenticated teacher.
    
    Returns a list of bookings for all classes where the current user is the teacher.
    Optional filtering by booking status is available.
    Requires teacher role authentication.
    """
    # Check if user has teacher role
    has_teacher_role = any(role.name == "teacher" for role in current_user.roles)
    if not has_teacher_role:
        raise HTTPException(status_code=403, detail="Only teachers can view their class bookings")
    
    return booking_service.get_teacher_bookings(db, current_user.id, status)

@router.get("/{booking_id}", response_model=BookingWithDetails)
def get_booking(
    booking_id: int = Path(..., title="The ID of the booking to get"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get detailed information about a specific booking.
    
    Returns detailed information about a booking, including related class and slot details.
    Access is restricted to:
    - The student who made the booking
    - The teacher of the class
    - Admin users
    """
    booking = booking_service.get_booking_with_details(db, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    # Check if user is authorized to view this booking
    is_admin = any(role.name == "admin" for role in current_user.roles)
    is_student = booking.student_id == current_user.id
    
    # Check if user is the teacher of the class
    is_teacher = False
    if booking.slot and booking.slot.class_obj and booking.slot.class_obj.teacher_id == current_user.id:
        is_teacher = True
    
    if not (is_admin or is_student or is_teacher):
        raise HTTPException(status_code=403, detail="You are not authorized to view this booking")
    
    return booking

@router.post("/", response_model=Booking)
def create_booking(
    booking_data: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new class booking.
    
    Creates a new booking for a specific class slot.
    Only students can create bookings.
    The slot must exist and be available for booking.
    """
    # Check if user has student role
    has_student_role = any(role.name == "student" for role in current_user.roles)
    if not has_student_role:
        raise HTTPException(status_code=403, detail="Only students can create bookings")
    
    booking = booking_service.create_booking(db, booking_data, current_user.id)
    if not booking:
        raise HTTPException(status_code=400, detail="Could not create booking. The slot may not exist or is not available.")
    
    return booking

@router.put("/{booking_id}", response_model=Booking)
def update_booking(
    booking_id: int,
    booking_data: BookingUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Update the status of an existing booking.
    
    Access restrictions:
    - Students can only cancel their own bookings
    - Teachers can update bookings for their classes
    - Admins can update any booking
    """
    # Get the booking
    booking = booking_service.get_booking(db, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    # Check if user is authorized to update this booking
    is_admin = any(role.name == "admin" for role in current_user.roles)
    is_student = booking.student_id == current_user.id
    
    # Students can only cancel their bookings
    if is_student and booking_data.status != BookingStatus.CANCELLED:
        raise HTTPException(status_code=403, detail="Students can only cancel their bookings")
    
    # Check if user is the teacher of the class
    is_teacher = False
    slot = db.query(ClassSlot).filter_by(id=booking.slot_id).first()
    if slot:
        class_obj = db.query(Class).filter_by(id=slot.class_id).first()
        if class_obj and class_obj.teacher_id == current_user.id:
            is_teacher = True
    
    if not (is_admin or is_student or is_teacher):
        raise HTTPException(status_code=403, detail="You are not authorized to update this booking")
    
    # Establecer quién canceló la reserva para las notificaciones por correo
    if booking_data.status == BookingStatus.CANCELLED:
        if is_student:
            booking_data.cancelled_by = "student"
        elif is_teacher:
            booking_data.cancelled_by = "teacher"
    
    updated_booking = booking_service.update_booking(db, booking_id, booking_data)
    if not updated_booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    return updated_booking

@router.delete("/{booking_id}")
def delete_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete an existing booking.
    
    Access restrictions:
    - Students can only delete their own bookings
    - Teachers can delete bookings for their classes
    - Admins can delete any booking
    """
    # Get the booking
    booking = booking_service.get_booking(db, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    # Check if user is authorized to delete this booking
    is_admin = any(role.name == "admin" for role in current_user.roles)
    is_student = booking.student_id == current_user.id
    
    # Check if user is the teacher of the class
    is_teacher = False
    slot = db.query(ClassSlot).filter_by(id=booking.slot_id).first()
    if slot:
        class_obj = db.query(Class).filter_by(id=slot.class_id).first()
        if class_obj and class_obj.teacher_id == current_user.id:
            is_teacher = True
    
    if not (is_admin or is_student or is_teacher):
        raise HTTPException(status_code=403, detail="You are not authorized to delete this booking")
    
    # Determinar quién está cancelando la reserva para las notificaciones por correo
    cancelled_by = None
    if is_student:
        cancelled_by = "student"
    elif is_teacher:
        cancelled_by = "teacher"
    
    result = booking_service.delete_booking(db, booking_id, cancelled_by)
    if not result:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    return {"message": "Booking deleted successfully"}
