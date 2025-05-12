from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session, joinedload
from datetime import datetime

from app.models.class_model import Class
from app.models.class_slot import ClassSlot
from app.models.booking import Booking
from app.models.class_category import ClassCategory
from app.models.class_type import ClassType
from app.schemas.class_schema import ClassCreate, ClassUpdate, ClassSlotCreate, ClassSlotUpdate


class ClassRepository:
    @staticmethod
    def get_classes(db: Session, skip: int = 0, limit: int = 100, filters: Dict[str, Any] = None) -> List[Class]:
        # Utilizar joinedload para cargar los datos del profesor de manera eficiente
        query = db.query(Class).options(joinedload(Class.teacher))
        
        if filters:
            if "category" in filters and filters["category"]:
                query = query.filter(Class.category == filters["category"])
            if "teacher_id" in filters and filters["teacher_id"]:
                query = query.filter(Class.teacher_id == filters["teacher_id"])
            if "price_min" in filters and filters["price_min"] is not None:
                query = query.filter(Class.price >= filters["price_min"])
            if "price_max" in filters and filters["price_max"] is not None:
                query = query.filter(Class.price <= filters["price_max"])
            if "class_type" in filters and filters["class_type"] and filters["class_type"] != "0":
                try:
                    # Intentar convertir el string a enum si es necesario
                    from app.models.class_type import ClassType
                    class_type_value = filters["class_type"]
                    if isinstance(class_type_value, str) and class_type_value in [e.value for e in ClassType]:
                        query = query.filter(Class.class_type == class_type_value)
                except (ValueError, TypeError):
                    # Si hay un error, ignorar este filtro
                    pass
        
        return query.offset(skip).limit(limit).all()

    @staticmethod
    def get_class(db: Session, class_id: int) -> Optional[Class]:
        return db.query(Class).filter(Class.id == class_id).first()

    @staticmethod
    def get_class_with_slots(db: Session, class_id: int) -> Optional[Class]:
        return db.query(Class).options(joinedload(Class.slots), joinedload(Class.teacher)).filter(Class.id == class_id).first()

    @staticmethod
    def create_class(db: Session, class_data: ClassCreate, teacher_id: int) -> Class:
        class_data_dict = class_data.dict()
        
        db_class = Class(**class_data_dict, teacher_id=teacher_id)
        db.add(db_class)
        db.commit()
        db.refresh(db_class)
        
        return db_class

    @staticmethod
    def update_class(db: Session, class_id: int, class_data: ClassUpdate) -> Optional[Class]:
        db_class = db.query(Class).filter(Class.id == class_id).first()
        if not db_class:
            return None
        
        for key, value in class_data.dict(exclude_unset=True).items():
            setattr(db_class, key, value)
        
        db.commit()
        db.refresh(db_class)
        return db_class

    @staticmethod
    def delete_class(db: Session, class_id: int) -> bool:
        db_class = db.query(Class).filter(Class.id == class_id).first()
        if not db_class:
            return False
        
        db.delete(db_class)
        db.commit()
        return True

    @staticmethod
    def get_class_slots(db: Session, class_id: int, available_only: bool = False) -> List[ClassSlot]:
        query = db.query(ClassSlot).filter(ClassSlot.class_id == class_id)
        
        if available_only:
            query = query.filter(ClassSlot.is_available == True)
            
        return query.all()

    @staticmethod
    def get_slot(db: Session, slot_id: int) -> Optional[ClassSlot]:
        return db.query(ClassSlot).filter(ClassSlot.id == slot_id).first()

    @staticmethod
    def create_slot(db: Session, slot_data: ClassSlotCreate) -> ClassSlot:
        db_slot = ClassSlot(**slot_data.dict())
        db.add(db_slot)
        db.commit()
        db.refresh(db_slot)
        return db_slot

    @staticmethod
    def update_slot(db: Session, slot_id: int, slot_data: ClassSlotUpdate) -> Optional[ClassSlot]:
        db_slot = db.query(ClassSlot).filter(ClassSlot.id == slot_id).first()
        if not db_slot:
            return None
        
        for key, value in slot_data.dict(exclude_unset=True).items():
            setattr(db_slot, key, value)
        
        db.commit()
        db.refresh(db_slot)
        return db_slot

    @staticmethod
    def delete_slot(db: Session, slot_id: int) -> bool:
        db_slot = db.query(ClassSlot).filter(ClassSlot.id == slot_id).first()
        if not db_slot:
            return False
        
        db.delete(db_slot)
        db.commit()
        return True

    @staticmethod
    def search_classes_by_location(db: Session, latitude: float, longitude: float, radius: float = 10.0, 
                                  skip: int = 0, limit: int = 100) -> List[Class]:
        """
        Search for classes within a certain radius (in km) of a given location
        This is a simplified approach - for production, consider using PostGIS or similar
        """
        # This is a simplified approach using Euclidean distance
        # For more accurate results, you would need to use the Haversine formula or PostGIS
        classes = db.query(Class).filter(
            Class.latitude.isnot(None),
            Class.longitude.isnot(None)
        ).all()
        
        # Filter classes based on distance
        result = []
        for cls in classes:
            # Simple distance calculation (not accurate for long distances)
            # For a more accurate calculation, use the Haversine formula
            distance = ((cls.latitude - latitude) ** 2 + (cls.longitude - longitude) ** 2) ** 0.5 * 111  # Approx km per degree
            if distance <= radius:
                cls.distance = distance  # Add distance attribute
                result.append(cls)
        
        # Sort by distance
        result.sort(key=lambda x: x.distance)
        
        # Apply pagination
        return result[skip:skip+limit]

    @staticmethod
    def get_classes_with_booked_slots_by_student(db: Session, student_id: int, skip: int = 0, limit: int = 100) -> List[Dict]:
        # Obtener clases con slots reservados por el estudiante
        # Usamos distinct para evitar duplicados si un estudiante tiene múltiples reservas en la misma clase
        # Solo incluimos reservas confirmadas (no canceladas)
        from app.models.booking_status import BookingStatus
        classes_query = db.query(Class).distinct().join(
            ClassSlot, Class.id == ClassSlot.class_id
        ).join(
            Booking, ClassSlot.id == Booking.slot_id
        ).filter(
            Booking.student_id == student_id,
            Booking.status == BookingStatus.CONFIRMED  # Solo reservas confirmadas
        ).options(
            joinedload(Class.teacher)
        ).offset(skip).limit(limit)
        
        classes = classes_query.all()
        
        # Para cada clase, obtener los slots reservados por el estudiante
        result = []
        for class_obj in classes:
            # Obtener los slots reservados por el estudiante para esta clase junto con la información de la reserva
            # Solo incluimos reservas confirmadas (no canceladas)
            from app.models.booking_status import BookingStatus
            bookings_with_slots = db.query(Booking, ClassSlot).join(
                ClassSlot, Booking.slot_id == ClassSlot.id
            ).filter(
                ClassSlot.class_id == class_obj.id,
                Booking.student_id == student_id,
                Booking.status == BookingStatus.CONFIRMED  # Solo reservas confirmadas
            ).all()
            
            # Transformar los slots y añadir la información de booking
            booked_slots = []
            for booking, slot in bookings_with_slots:
                # Convertir el slot a diccionario para poder añadir el ID de la reserva
                slot_dict = {
                    "id": slot.id,
                    "class_id": slot.class_id,
                    "start_time": slot.start_time,
                    "end_time": slot.end_time,
                    "is_available": slot.is_available,
                    "calendar_event_id": slot.calendar_event_id,
                    "created_at": slot.created_at,
                    "updated_at": slot.updated_at,
                    "booking_id": booking.id  # Añadimos el ID de la reserva
                }
                booked_slots.append(slot_dict)
            
            # Crear una copia de la clase con solo los slots reservados
            class_dict = {
                "class_obj": class_obj,
                "booked_slots": booked_slots
            }
            result.append(class_dict)
        
        return result
