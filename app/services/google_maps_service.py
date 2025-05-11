import os
import requests
from typing import Optional, Dict, Any, Tuple
import logging

logger = logging.getLogger(__name__)

class GoogleMapsService:
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_MAPS_API_KEY")
        self.base_url = "https://maps.googleapis.com/maps/api"
        if not self.api_key:
            logger.warning("GOOGLE_MAPS_API_KEY no está configurado. Se usará un modo simulado.")
        
    def geocode_address(self, address: str) -> Optional[Dict[str, Any]]:
        """
        Convert an address to geographic coordinates (latitude and longitude)
        """
        if not self.api_key:
            logger.info(f"Modo simulado: Geocodificando dirección: {address}")
            # Devolver datos simulados basados en la dirección
            # Esto es solo para desarrollo, en producción necesitarás la API key
            
            # Coordenadas simuladas para algunas ciudades comunes
            mock_locations = {
                "bogota": {"lat": 4.7110, "lng": -74.0721},
                "medellin": {"lat": 6.2476, "lng": -75.5658},
                "cali": {"lat": 3.4516, "lng": -76.5320},
                "barranquilla": {"lat": 10.9639, "lng": -74.7964},
                "cartagena": {"lat": 10.3932, "lng": -75.4832}
            }
            
            # Buscar una coincidencia aproximada
            address_lower = address.lower()
            for city, coords in mock_locations.items():
                if city in address_lower:
                    return {
                        "address": address,
                        "latitude": coords["lat"],
                        "longitude": coords["lng"],
                        "place_id": f"mock-place-id-{city}"
                    }
            
            # Si no hay coincidencia, usar coordenadas predeterminadas (Bogotá)
            return {
                "address": address,
                "latitude": 4.7110,
                "longitude": -74.0721,
                "place_id": "mock-place-id-default"
            }
            
        url = f"{self.base_url}/geocode/json"
        params = {
            "address": address,
            "key": self.api_key
        }
        
        try:
            response = requests.get(url, params=params)
            data = response.json()
            
            if data["status"] == "OK" and data["results"]:
                result = data["results"][0]
                location = result["geometry"]["location"]
                place_id = result.get("place_id")
                
                return {
                    "address": result["formatted_address"],
                    "latitude": location["lat"],
                    "longitude": location["lng"],
                    "place_id": place_id
                }
        except Exception as e:
            logger.error(f"Error al geocodificar dirección: {e}")
        
        return None
        
    def get_place_details(self, place_id: str) -> Optional[Dict[str, Any]]:
        """
        Get details about a place using its place_id
        """
        if not self.api_key:
            logger.info(f"Modo simulado: Obteniendo detalles del lugar: {place_id}")
            # Devolver datos simulados basados en el place_id
            if place_id.startswith("mock-place-id-"):
                city = place_id.replace("mock-place-id-", "")
                if city == "default":
                    city = "Bogotá"
                
                return {
                    "name": f"{city.capitalize()}",
                    "formatted_address": f"Dirección simulada en {city.capitalize()}",
                    "geometry": {
                        "location": {
                            "lat": 4.7110 if city == "default" else 0.0,
                            "lng": -74.0721 if city == "default" else 0.0
                        }
                    },
                    "url": f"https://maps.google.com/?q={city}"
                }
            return None
            
        url = f"{self.base_url}/place/details/json"
        params = {
            "place_id": place_id,
            "fields": "name,formatted_address,geometry,url",
            "key": self.api_key
        }
        
        try:
            response = requests.get(url, params=params)
            data = response.json()
            
            if data["status"] == "OK" and "result" in data:
                return data["result"]
        except Exception as e:
            logger.error(f"Error al obtener detalles del lugar: {e}")
        
        return None
        
    def calculate_distance(self, origin: Tuple[float, float], destination: Tuple[float, float]) -> Optional[Dict[str, Any]]:
        """
        Calculate distance and duration between two points
        origin and destination should be tuples of (latitude, longitude)
        """
        if not self.api_key:
            logger.info(f"Modo simulado: Calculando distancia entre {origin} y {destination}")
            # Calcular una distancia aproximada usando la fórmula de Haversine
            import math
            
            # Radio de la Tierra en km
            R = 6371.0
            
            lat1, lon1 = origin
            lat2, lon2 = destination
            
            # Convertir a radianes
            lat1_rad = math.radians(lat1)
            lon1_rad = math.radians(lon1)
            lat2_rad = math.radians(lat2)
            lon2_rad = math.radians(lon2)
            
            # Diferencias
            dlon = lon2_rad - lon1_rad
            dlat = lat2_rad - lat1_rad
            
            # Fórmula de Haversine
            a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
            c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
            distance = R * c
            
            # Estimar duración (60 km/h de velocidad promedio)
            duration_hours = distance / 60.0
            duration_seconds = int(duration_hours * 3600)
            
            return {
                "distance": {
                    "text": f"{distance:.1f} km",
                    "value": int(distance * 1000)  # en metros
                },
                "duration": {
                    "text": f"{int(duration_hours * 60)} mins",
                    "value": duration_seconds
                }
            }
            
        url = f"{self.base_url}/distancematrix/json"
        params = {
            "origins": f"{origin[0]},{origin[1]}",
            "destinations": f"{destination[0]},{destination[1]}",
            "mode": "driving",
            "key": self.api_key
        }
        
        try:
            response = requests.get(url, params=params)
            data = response.json()
            
            if data["status"] == "OK" and data["rows"]:
                element = data["rows"][0]["elements"][0]
                if element["status"] == "OK":
                    return {
                        "distance": element["distance"],
                        "duration": element["duration"]
                    }
        except Exception as e:
            logger.error(f"Error al calcular distancia: {e}")
        
        return None
    
    def reverse_geocode(self, latitude: float, longitude: float) -> Optional[Dict[str, Any]]:
        """
        Convert geographic coordinates (latitude and longitude) to an address
        """
        if not self.api_key:
            logger.info(f"Modo simulado: Geocodificación inversa para: {latitude}, {longitude}")
            # Devolver datos simulados basados en las coordenadas
            # Esto es solo para desarrollo, en producción necesitarás la API key
            
            # Direcciones simuladas para algunas coordenadas comunes
            mock_addresses = {
                # Bogotá
                "4.711,-74.0721": "Bogotá, Colombia",
                # Medellín
                "6.2476,-75.5658": "Medellín, Antioquia, Colombia",
                # Cali
                "3.4516,-76.532": "Cali, Valle del Cauca, Colombia",
                # Barranquilla
                "10.9639,-74.7964": "Barranquilla, Atlántico, Colombia",
                # Cartagena
                "10.3932,-75.4832": "Cartagena, Bolívar, Colombia"
            }
            
            # Redondear coordenadas para comparación
            rounded_lat = round(latitude, 4)
            rounded_lng = round(longitude, 4)
            coord_key = f"{rounded_lat},{rounded_lng}"
            
            if coord_key in mock_addresses:
                formatted_address = mock_addresses[coord_key]
            else:
                # Si no hay coincidencia, usar una dirección genérica
                formatted_address = f"Dirección simulada para {latitude}, {longitude}"
            
            return {
                "address": formatted_address,
                "latitude": latitude,
                "longitude": longitude,
                "place_id": f"mock-place-id-{coord_key}"
            }
            
        url = f"{self.base_url}/geocode/json"
        params = {
            "latlng": f"{latitude},{longitude}",
            "key": self.api_key
        }
        
        try:
            response = requests.get(url, params=params)
            data = response.json()
            
            if data["status"] == "OK" and data["results"]:
                result = data["results"][0]
                place_id = result.get("place_id")
                
                return {
                    "address": result["formatted_address"],
                    "latitude": latitude,
                    "longitude": longitude,
                    "place_id": place_id
                }
        except Exception as e:
            logger.error(f"Error en geocodificación inversa: {e}")
        
        return None
