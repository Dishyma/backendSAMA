import os
import datetime
import uuid
import logging
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)

# Importaciones condicionales para evitar errores si las bibliotecas no están instaladas
try:
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    GOOGLE_API_AVAILABLE = True
except ImportError:
    logger.warning("Google API client no está instalado. Se usará modo simulado.")
    GOOGLE_API_AVAILABLE = False

class GoogleCalendarService:
    def __init__(self):
        self.credentials_file = os.getenv("GOOGLE_CALENDAR_CREDENTIALS_FILE")
        self.calendar_id = os.getenv("GOOGLE_CALENDAR_ID", "primary")
        self.scopes = ["https://www.googleapis.com/auth/calendar"]
        self.mock_events = {}  # Para almacenar eventos simulados
        
        # Solo intentar crear el servicio si las bibliotecas están disponibles
        self.service = None
        if GOOGLE_API_AVAILABLE:
            try:
                self.service = self._create_service()
            except Exception as e:
                logger.warning(f"No se pudo crear el servicio de Google Calendar: {e}")
                logger.warning("Se usará modo simulado para Google Calendar.")
        
    def _create_service(self):
        """Create and return a Google Calendar service object"""
        if not self.credentials_file:
            logger.warning("GOOGLE_CALENDAR_CREDENTIALS_FILE no está configurado")
            return None
            
        if not os.path.exists(self.credentials_file):
            logger.warning(f"Archivo de credenciales no encontrado: {self.credentials_file}")
            return None
            
        credentials = service_account.Credentials.from_service_account_file(
            self.credentials_file, scopes=self.scopes
        )
        
        return build("calendar", "v3", credentials=credentials)
        
    def create_event(self, 
                     summary: str, 
                     start_time: datetime.datetime, 
                     end_time: datetime.datetime,
                     description: Optional[str] = None,
                     location: Optional[str] = None,
                     attendees: Optional[List[Dict[str, str]]] = None) -> Optional[str]:
        """
        Create a calendar event and return its ID
        
        Args:
            summary: Event title
            start_time: Start time (datetime)
            end_time: End time (datetime)
            description: Event description
            location: Event location
            attendees: List of attendees [{"email": "email@example.com"}]
        
        Returns:
            Event ID if successful, None otherwise
        """
        # Si el servicio no está disponible, usar modo simulado
        if not self.service:
            event_id = f"mock-event-{uuid.uuid4()}"
            logger.info(f"Modo simulado: Creando evento '{summary}' con ID {event_id}")
            
            # Guardar evento simulado
            self.mock_events[event_id] = {
                "id": event_id,
                "summary": summary,
                "start": {
                    "dateTime": start_time.isoformat(),
                    "timeZone": "America/Bogota",
                },
                "end": {
                    "dateTime": end_time.isoformat(),
                    "timeZone": "America/Bogota",
                },
                "description": description,
                "location": location,
                "attendees": attendees or []
            }
            
            return event_id
        
        # Si el servicio está disponible, usar la API real
        try:
            event = {
                "summary": summary,
                "start": {
                    "dateTime": start_time.isoformat(),
                    "timeZone": "America/Bogota",  # Adjust for your timezone
                },
                "end": {
                    "dateTime": end_time.isoformat(),
                    "timeZone": "America/Bogota",  # Adjust for your timezone
                },
            }
            
            if description:
                event["description"] = description
                
            if location:
                event["location"] = location
                
            if attendees:
                event["attendees"] = attendees
                
            created_event = self.service.events().insert(
                calendarId=self.calendar_id,
                body=event,
                sendUpdates="all"  # Send emails to attendees
            ).execute()
            
            return created_event.get("id")
            
        except Exception as error:
            logger.error(f"Error al crear evento: {error}")
            return None
            
    def update_event(self, 
                     event_id: str,
                     summary: Optional[str] = None,
                     start_time: Optional[datetime.datetime] = None,
                     end_time: Optional[datetime.datetime] = None,
                     description: Optional[str] = None,
                     location: Optional[str] = None,
                     attendees: Optional[List[Dict[str, str]]] = None) -> bool:
        """
        Update an existing calendar event
        
        Returns:
            True if successful, False otherwise
        """
        # Si el servicio no está disponible, usar modo simulado
        if not self.service:
            if event_id in self.mock_events:
                logger.info(f"Modo simulado: Actualizando evento {event_id}")
                event = self.mock_events[event_id]
                
                # Actualizar el evento con nuevos valores
                if summary:
                    event["summary"] = summary
                    
                if start_time:
                    event["start"] = {
                        "dateTime": start_time.isoformat(),
                        "timeZone": "America/Bogota",
                    }
                    
                if end_time:
                    event["end"] = {
                        "dateTime": end_time.isoformat(),
                        "timeZone": "America/Bogota",
                    }
                    
                if description:
                    event["description"] = description
                    
                if location:
                    event["location"] = location
                    
                if attendees:
                    event["attendees"] = attendees
                
                return True
            else:
                logger.warning(f"Modo simulado: Evento {event_id} no encontrado")
                return False
        
        # Si el servicio está disponible, usar la API real
        try:
            # First get the existing event
            event = self.service.events().get(
                calendarId=self.calendar_id,
                eventId=event_id
            ).execute()
            
            # Update the event with new values
            if summary:
                event["summary"] = summary
                
            if start_time:
                event["start"] = {
                    "dateTime": start_time.isoformat(),
                    "timeZone": "America/Bogota",  # Adjust for your timezone
                }
                
            if end_time:
                event["end"] = {
                    "dateTime": end_time.isoformat(),
                    "timeZone": "America/Bogota",  # Adjust for your timezone
                }
                
            if description:
                event["description"] = description
                
            if location:
                event["location"] = location
                
            if attendees:
                event["attendees"] = attendees
                
            self.service.events().update(
                calendarId=self.calendar_id,
                eventId=event_id,
                body=event,
                sendUpdates="all"
            ).execute()
            
            return True
            
        except Exception as error:
            logger.error(f"Error al actualizar evento: {error}")
            return False
            
    def delete_event(self, event_id: str) -> bool:
        """
        Delete a calendar event
        
        Returns:
            True if successful, False otherwise
        """
        # Si el servicio no está disponible, usar modo simulado
        if not self.service:
            if event_id in self.mock_events:
                logger.info(f"Modo simulado: Eliminando evento {event_id}")
                del self.mock_events[event_id]
                return True
            else:
                logger.warning(f"Modo simulado: Evento {event_id} no encontrado para eliminar")
                return False
        
        # Si el servicio está disponible, usar la API real
        try:
            self.service.events().delete(
                calendarId=self.calendar_id,
                eventId=event_id,
                sendUpdates="all"
            ).execute()
            
            return True
            
        except Exception as error:
            logger.error(f"Error al eliminar evento: {error}")
            return False
            
    def get_event(self, event_id: str) -> Optional[Dict[str, Any]]:
        """
        Get details of a calendar event
        
        Returns:
            Event details if successful, None otherwise
        """
        # Si el servicio no está disponible, usar modo simulado
        if not self.service:
            if event_id in self.mock_events:
                logger.info(f"Modo simulado: Obteniendo evento {event_id}")
                return self.mock_events[event_id]
            else:
                logger.warning(f"Modo simulado: Evento {event_id} no encontrado")
                return None
        
        # Si el servicio está disponible, usar la API real
        try:
            event = self.service.events().get(
                calendarId=self.calendar_id,
                eventId=event_id
            ).execute()
            
            return event
            
        except Exception as error:
            logger.error(f"Error al obtener evento: {error}")
            return None
