from typing import List, Optional
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.schemas.location import CountryModel, StateModel, CityModel, GeocodingResult
from app.models.location import Country, State, City
from app.repositories.location import location_repository
from app.services.google_maps_service import GoogleMapsService


class LocationService:
    """Servicio para interactuar con los datos de ubicación"""
    
    def __init__(self):
        self.maps_service = GoogleMapsService()
    
    def get_all_countries(self, db: Session) -> List[CountryModel]:
        """Obtiene todos los países"""
        countries = location_repository.get_all_countries(db)
        return [self._country_to_schema(country) for country in countries]
    
    def get_country(self, db: Session, country_code: str) -> CountryModel:
        """Obtiene un país específico por su código ISO2"""
        country = location_repository.get_country_by_code(db, country_code)
        if not country:
            raise HTTPException(status_code=404, detail="País no encontrado")
        return self._country_to_schema(country)
    
    def get_country_by_id(self, db: Session, country_id: int) -> CountryModel:
        """Obtiene un país específico por su ID"""
        country = location_repository.get_country_by_id(db, country_id)
        if not country:
            raise HTTPException(status_code=404, detail="País no encontrado")
        return self._country_to_schema(country)
    
    def get_states_by_country(self, db: Session, country_code: str) -> List[StateModel]:
        """Obtiene todos los estados/provincias/departamentos de un país"""
        country = location_repository.get_country_by_code(db, country_code)
        if not country:
            raise HTTPException(status_code=404, detail="País no encontrado")
        
        states = location_repository.get_states_by_country_id(db, country.id)
        return [self._state_to_schema(state) for state in states]
    
    def get_states_by_country_id(self, db: Session, country_id: int) -> List[StateModel]:
        """Obtiene todos los estados/provincias/departamentos de un país por su ID"""
        states = location_repository.get_states_by_country_id(db, country_id)
        return [self._state_to_schema(state) for state in states]
    
    def get_state(self, db: Session, country_code: str, state_code: str) -> StateModel:
        """Obtiene un estado específico por el código del país y el código del estado"""
        country = location_repository.get_country_by_code(db, country_code)
        if not country:
            raise HTTPException(status_code=404, detail="País no encontrado")
        
        state = location_repository.get_state_by_codes(db, country.id, state_code)
        if not state:
            raise HTTPException(status_code=404, detail="Estado no encontrado")
        
        return self._state_to_schema(state)
    
    def get_state_by_id(self, db: Session, state_id: int) -> StateModel:
        """Obtiene un estado específico por su ID"""
        state = location_repository.get_state_by_id(db, state_id)
        if not state:
            raise HTTPException(status_code=404, detail="Estado no encontrado")
        return self._state_to_schema(state)
    
    def get_cities_by_country(self, db: Session, country_code: str) -> List[CityModel]:
        """Obtiene todas las ciudades de un país"""
        country = location_repository.get_country_by_code(db, country_code)
        if not country:
            raise HTTPException(status_code=404, detail="País no encontrado")
        
        # Obtener todos los estados del país
        states = location_repository.get_states_by_country_id(db, country.id)
        state_ids = [state.id for state in states]
        
        # Obtener todas las ciudades de esos estados
        cities = location_repository.get_cities_by_state_ids(db, state_ids)
        
        return [self._city_to_schema(city) for city in cities]
    
    def get_cities_by_state(self, db: Session, country_code: str, state_code: str) -> List[CityModel]:
        """Obtiene todas las ciudades de un estado"""
        country = location_repository.get_country_by_code(db, country_code)
        if not country:
            raise HTTPException(status_code=404, detail="País no encontrado")
        
        state = location_repository.get_state_by_codes(db, country.id, state_code)
        if not state:
            raise HTTPException(status_code=404, detail="Estado no encontrado")
        
        cities = location_repository.get_cities_by_state_id(db, state.id)
        
        return [self._city_to_schema(city) for city in cities]
    
    def get_cities_by_state_id(self, db: Session, state_id: int) -> List[CityModel]:
        """Obtiene todas las ciudades de un estado por su ID"""
        cities = location_repository.get_cities_by_state_id(db, state_id)
        return [self._city_to_schema(city) for city in cities]
    
    def get_city_by_id(self, db: Session, city_id: int) -> Optional[CityModel]:
        """Obtiene una ciudad específica por su ID"""
        city = location_repository.get_city_by_id(db, city_id)
        if not city:
            return None
        return self._city_to_schema(city)
    
    def search_cities(self, db: Session, query: str, country_id: Optional[int] = None, state_id: Optional[int] = None) -> List[CityModel]:
        """Busca ciudades por nombre, opcionalmente filtradas por país o estado"""
        state_ids = None
        
        if state_id:
            state_ids = [state_id]
        elif country_id:
            # Obtener todos los estados del país
            states = location_repository.get_states_by_country_id(db, country_id)
            state_ids = [state.id for state in states]
        
        cities = location_repository.search_cities_by_name(db, query, state_ids)
        
        return [self._city_to_schema(city) for city in cities]
    
    def _country_to_schema(self, country: Country) -> CountryModel:
        """Convierte un modelo de país a su esquema correspondiente"""
        return CountryModel(
            id=country.id,
            name=country.name,
            iso2=country.iso2,
            iso3=country.iso3,
            phone_code=country.phone_code if hasattr(country, 'phone_code') else country.phonecode,
            capital=country.capital,
            currency=country.currency,
            native=country.native,
            emoji=country.emoji,
            emojiU=country.emojiU
        )
    
    def _state_to_schema(self, state: State) -> StateModel:
        """Convierte un modelo de estado a su esquema correspondiente"""
        return StateModel(
            id=state.id,
            name=state.name,
            country_id=state.country_id,
            country_code=state.country.iso2 if state.country else None,
            state_code=state.state_code,
            latitude=state.latitude,
            longitude=state.longitude
        )
    
    def _city_to_schema(self, city: City) -> CityModel:
        """Convierte un modelo de ciudad a su esquema correspondiente"""
        return CityModel(
            id=city.id,
            name=city.name,
            state_id=city.state_id,
            state_code=city.state.state_code if city.state else None,
            country_id=city.state.country_id if city.state else None,
            country_code=city.state.country.iso2 if city.state and city.state.country else None,
            latitude=city.latitude,
            longitude=city.longitude
        )
    
    def geocode_address(self, address: str) -> Optional[GeocodingResult]:
        """Geocodifica una dirección para obtener sus coordenadas"""
        location_data = self.maps_service.geocode_address(address)
        if location_data:
            return GeocodingResult(**location_data)
        return None
    
    def reverse_geocode(self, latitude: float, longitude: float) -> Optional[GeocodingResult]:
        """Geocodificación inversa: convierte coordenadas en una dirección"""
        location_data = self.maps_service.reverse_geocode(latitude, longitude)
        if location_data:
            return GeocodingResult(**location_data)
        return None


location_service = LocationService()
