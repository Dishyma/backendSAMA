from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.location import Country, State, City


class LocationRepository:
    """Repositorio para acceder a los datos de ubicación en la base de datos"""
    
    def get_all_countries(self, db: Session) -> List[Country]:
        """Obtiene todos los países"""
        return db.query(Country).all()
    
    def get_country_by_code(self, db: Session, country_code: str) -> Optional[Country]:
        """Obtiene un país específico por su código ISO2"""
        return db.query(Country).filter(Country.iso2 == country_code.upper()).first()
    
    def get_country_by_id(self, db: Session, country_id: int) -> Optional[Country]:
        """Obtiene un país específico por su ID"""
        return db.query(Country).filter(Country.id == country_id).first()
    
    def get_states_by_country_id(self, db: Session, country_id: int) -> List[State]:
        """Obtiene todos los estados/provincias/departamentos de un país por su ID"""
        return db.query(State).filter(State.country_id == country_id).all()
    
    def get_state_by_codes(self, db: Session, country_id: int, state_code: str) -> Optional[State]:
        """Obtiene un estado específico por el ID del país y el código del estado"""
        return db.query(State).filter(
            State.country_id == country_id,
            State.state_code == state_code.upper()
        ).first()
    
    def get_state_by_id(self, db: Session, state_id: int) -> Optional[State]:
        """Obtiene un estado específico por su ID"""
        return db.query(State).filter(State.id == state_id).first()
    
    def get_cities_by_state_id(self, db: Session, state_id: int) -> List[City]:
        """Obtiene todas las ciudades de un estado por su ID"""
        return db.query(City).filter(City.state_id == state_id).all()
    
    def get_cities_by_state_ids(self, db: Session, state_ids: List[int]) -> List[City]:
        """Obtiene todas las ciudades de varios estados por sus IDs"""
        return db.query(City).filter(City.state_id.in_(state_ids)).all()
    
    def get_city_by_id(self, db: Session, city_id: int) -> Optional[City]:
        """Obtiene una ciudad específica por su ID"""
        return db.query(City).filter(City.id == city_id).first()
    
    def search_cities_by_name(self, db: Session, query: str, state_ids: Optional[List[int]] = None) -> List[City]:
        """Busca ciudades por nombre, opcionalmente filtradas por estados"""
        cities_query = db.query(City)
        
        if state_ids:
            cities_query = cities_query.filter(City.state_id.in_(state_ids))
        
        return cities_query.filter(City.name.ilike(f"%{query}%")).all()


location_repository = LocationRepository()
