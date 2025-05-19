from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime

from app.repositories.class_repository import ClassRepository
from app.repositories.review_repository import ReviewRepository
from app.schemas.class_schema import ClassCreate, ClassUpdate, ClassSlotBase, ClassSlotCreate, ClassSlotUpdate, GoogleMapsLocation
from app.services.google_maps_service import GoogleMapsService
from app.services.google_calendar_service import GoogleCalendarService

class ClassService:
    def __init__(self):
        self.class_repository = ClassRepository()
        self.maps_service = GoogleMapsService()
        self.calendar_service = GoogleCalendarService()
        self.review_repository = ReviewRepository()
        
    def get_classes(self, db: Session, skip: int = 0, limit: int = 100, filters: Dict[str, Any] = None) -> List:
        classes = self.class_repository.get_classes(db, skip, limit, filters)
        
        # Agregar información de reviews a cada clase
        for class_obj in classes:
            class_obj.average_rating = self.review_repository.get_class_average_rating(db, class_obj.id)
            class_obj.total_reviews = self.review_repository.get_class_review_count(db, class_obj.id)
            
        return classes
        
    def get_class(self, db: Session, class_id: int) -> Optional[Any]:
        class_obj = self.class_repository.get_class(db, class_id)
        
        if class_obj:
            # Agregar información de reviews a la clase
            class_obj.average_rating = self.review_repository.get_class_average_rating(db, class_id)
            class_obj.total_reviews = self.review_repository.get_class_review_count(db, class_id)
            
        return class_obj
        
    def get_class_with_slots(self, db: Session, class_id: int) -> Optional[Any]:
        class_obj = self.class_repository.get_class_with_slots(db, class_id)
        
        if class_obj:
            # Agregar información de reviews a la clase
            class_obj.average_rating = self.review_repository.get_class_average_rating(db, class_id)
            class_obj.total_reviews = self.review_repository.get_class_review_count(db, class_id)
            
        return class_obj
        
    def create_class(self, db: Session, class_data: ClassCreate, teacher_id: int) -> Any:
        # Solo geocodificar si se proporciona una ubicación pero no coordenadas
        # Si ya se proporcionan latitud y longitud, respetarlas
        if class_data.location and (class_data.latitude is None or class_data.longitude is None):
            location_data = self.maps_service.geocode_address(class_data.location)
            if location_data:
                class_data.latitude = location_data["latitude"]
                class_data.longitude = location_data["longitude"]
        
        # Create the class
        db_class = self.class_repository.create_class(db, class_data, teacher_id)
        
        return db_class
        
    def update_class(self, db: Session, class_id: int, class_data: ClassUpdate) -> Optional[Any]:
        # Solo geocodificar si se actualiza la ubicación pero no se actualizan las coordenadas
        # Si se proporcionan nuevas coordenadas, respetarlas
        if class_data.location and class_data.latitude is None and class_data.longitude is None:
            location_data = self.maps_service.geocode_address(class_data.location)
            if location_data:
                class_data.latitude = location_data["latitude"]
                class_data.longitude = location_data["longitude"]
                
        return self.class_repository.update_class(db, class_id, class_data)
        
    def _get_safe_location(self, class_obj) -> str:
        """
        Devuelve una ubicación segura sin exponer la dirección completa del profesor.
        Solo incluye la ciudad y el país, o información de clase virtual.
        """
        if not class_obj:
            return ""
            
        # Si es una clase virtual, usar la plataforma virtual
        if class_obj.is_virtual:
            return f"Clase virtual - {class_obj.virtual_platform}"
            
        # Para clases presenciales, solo mostrar ciudad y país, no la dirección completa
        location_parts = []
        
        # Agregar ciudad si está disponible
        if hasattr(class_obj, 'city_name') and class_obj.city_name:
            location_parts.append(class_obj.city_name)
        elif hasattr(class_obj, 'city') and class_obj.city:
            location_parts.append(class_obj.city)
            
        # Agregar país si está disponible
        if hasattr(class_obj, 'country_name') and class_obj.country_name:
            location_parts.append(class_obj.country_name)
        elif hasattr(class_obj, 'country') and class_obj.country:
            location_parts.append(class_obj.country)
            
        return ", ".join(location_parts) if location_parts else "Ubicación no especificada"
    
    def delete_class(self, db: Session, class_id: int) -> bool:
        # Get all slots to delete calendar events
        slots = self.class_repository.get_class_slots(db, class_id)
        
        # Delete calendar events
        for slot in slots:
            if slot.calendar_event_id:
                self.calendar_service.delete_event(slot.calendar_event_id)
                
        # Delete class (will cascade delete slots)
        return self.class_repository.delete_class(db, class_id)
        
    def get_class_slots(self, db: Session, class_id: int, available_only: bool = False) -> List:
        return self.class_repository.get_class_slots(db, class_id, available_only)
        
    def get_slot(self, db: Session, slot_id: int) -> Optional[Any]:
        return self.class_repository.get_slot(db, slot_id)
        
    def create_slot(self, db: Session, slot_data: ClassSlotCreate, class_id: int) -> Any:
        # Set class_id
        slot_data.class_id = class_id
        
        # Create slot
        db_slot = self.class_repository.create_slot(db, slot_data)
        
        # Get class for calendar event details
        db_class = self.class_repository.get_class(db, class_id)
        
        # Create calendar event
        if db_slot and db_class:
            event_id = self.calendar_service.create_event(
                summary=f"{db_class.title} - Class",
                start_time=db_slot.start_time,
                end_time=db_slot.end_time,
                description=db_class.description,
                # Usar solo la ciudad y país para la ubicación, no la dirección completa
                location=self._get_safe_location(db_class)
            )
            
            # Update slot with calendar event ID
            if event_id:
                self.class_repository.update_slot(db, db_slot.id, ClassSlotUpdate(calendar_event_id=event_id))
                db_slot.calendar_event_id = event_id
                
        return db_slot
        
    def create_slots_bulk(self, db: Session, slots_data: List[ClassSlotBase], class_id: int) -> List[Any]:
        """Create multiple slots at once for a class"""
        created_slots = []
        
        # Get class for calendar event details
        db_class = self.class_repository.get_class(db, class_id)
        if not db_class:
            return created_slots
        
        # Process each slot
        for slot_base in slots_data:
            # Create slot data with class_id
            slot_data = ClassSlotCreate(
                start_time=slot_base.start_time,
                end_time=slot_base.end_time,
                is_available=slot_base.is_available,
                class_id=class_id
            )
            
            # Create slot
            db_slot = self.class_repository.create_slot(db, slot_data)
            
            # Create calendar event
            if db_slot and db_class:
                event_id = self.calendar_service.create_event(
                    summary=f"{db_class.title} - Class",
                    start_time=db_slot.start_time,
                    end_time=db_slot.end_time,
                    description=db_class.description,
                    # Use only city and country for the location, not the complete address
                    location=self._get_safe_location(db_class)
                )
                
                # Update slot with calendar event ID
                if event_id:
                    self.class_repository.update_slot(db, db_slot.id, ClassSlotUpdate(calendar_event_id=event_id))
                    db_slot.calendar_event_id = event_id
            
            created_slots.append(db_slot)
        
        return created_slots
        
    def update_slot(self, db: Session, slot_id: int, slot_data: ClassSlotUpdate) -> Optional[Any]:
        # Get current slot
        current_slot = self.class_repository.get_slot(db, slot_id)
        if not current_slot:
            return None
            
        # Update calendar event if needed
        if current_slot.calendar_event_id and (slot_data.start_time or slot_data.end_time):
            # Get class for calendar event details
            db_class = self.class_repository.get_class(db, current_slot.class_id)
            
            # Update calendar event
            self.calendar_service.update_event(
                event_id=current_slot.calendar_event_id,
                start_time=slot_data.start_time if slot_data.start_time else current_slot.start_time,
                end_time=slot_data.end_time if slot_data.end_time else current_slot.end_time,
                summary=f"{db_class.title} - Class" if db_class else None,
                description=db_class.description if db_class else None,
                # Usar solo la ciudad y país para la ubicación, no la dirección completa
                location=self._get_safe_location(db_class) if db_class else None
            )
            
        # Update slot in database
        return self.class_repository.update_slot(db, slot_id, slot_data)
        
    def delete_slot(self, db: Session, slot_id: int) -> bool:
        # Get slot to delete calendar event
        slot = self.class_repository.get_slot(db, slot_id)
        
        # Delete calendar event
        if slot and slot.calendar_event_id:
            self.calendar_service.delete_event(slot.calendar_event_id)
            
        # Delete slot
        return self.class_repository.delete_slot(db, slot_id)
        
    def search_classes_by_location(self, db: Session, latitude: float, longitude: float, 
                                   radius: float = 10.0, skip: int = 0, limit: int = 100) -> List:
        return self.class_repository.search_classes_by_location(db, latitude, longitude, radius, skip, limit)
        
    def geocode_address(self, address: str) -> Optional[GoogleMapsLocation]:
        """Convert address to geographic coordinates using Google Maps API"""
        location_data = self.maps_service.geocode_address(address)
        if location_data:
            return GoogleMapsLocation(**location_data)
        return None

    def get_classes_with_booked_slots_by_student(self, db: Session, student_id: int, skip: int = 0, limit: int = 100) -> List[Dict]:
        """
        Obtiene todas las clases con sus slots reservados por un estudiante específico
        """
        classes_with_slots = self.class_repository.get_classes_with_booked_slots_by_student(db, student_id, skip, limit)
        
        # Agregar información de reviews a cada clase
        for class_with_slots in classes_with_slots:
            if 'class_obj' in class_with_slots and class_with_slots['class_obj']:
                class_obj = class_with_slots['class_obj']
                class_obj.average_rating = self.review_repository.get_class_average_rating(db, class_obj.id)
                class_obj.total_reviews = self.review_repository.get_class_review_count(db, class_obj.id)
        
        return classes_with_slots
