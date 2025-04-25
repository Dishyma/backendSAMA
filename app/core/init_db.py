import json
import logging
import os
from sqlalchemy.orm import Session

from app.models.location import Country, State, City

logger = logging.getLogger(__name__)


def init_location_data(db: Session) -> None:
    """
    Inicializa los datos de países, estados y ciudades en la base de datos
    a partir del archivo JSON.
    """
    # Verificar si ya hay datos en la base de datos
    if db.query(Country).count() > 0:
        logger.info("Los datos de ubicación ya están cargados en la base de datos")
        return

    # Ruta al archivo JSON
    json_file_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), 
        "models", 
        "countries+states+cities.json"
    )
    
    try:
        with open(json_file_path, 'r', encoding='utf-8') as file:
            countries_data = json.load(file)
        
        logger.info(f"Cargando {len(countries_data)} países en la base de datos...")
        
        # Procesar cada país
        for country_data in countries_data:
            # Crear el país
            country = Country(
                id=country_data.get("id"),
                name=country_data.get("name"),
                iso3=country_data.get("iso3"),
                iso2=country_data.get("iso2"),
                numeric_code=country_data.get("numeric_code"),
                phonecode=country_data.get("phonecode"),
                capital=country_data.get("capital"),
                currency=country_data.get("currency"),
                currency_name=country_data.get("currency_name"),
                currency_symbol=country_data.get("currency_symbol"),
                tld=country_data.get("tld"),
                native=country_data.get("native"),
                region=country_data.get("region"),
                region_id=country_data.get("region_id"),
                subregion=country_data.get("subregion"),
                subregion_id=country_data.get("subregion_id"),
                nationality=country_data.get("nationality"),
                latitude=float(country_data.get("latitude", 0)) if country_data.get("latitude") else None,
                longitude=float(country_data.get("longitude", 0)) if country_data.get("longitude") else None,
                emoji=country_data.get("emoji"),
                emojiU=country_data.get("emojiU")
            )
            db.add(country)
            
            # Procesar los estados del país
            states_data = country_data.get("states", [])
            for state_data in states_data:
                # Crear el estado
                state = State(
                    id=state_data.get("id"),
                    name=state_data.get("name"),
                    state_code=state_data.get("state_code"),
                    type=state_data.get("type"),
                    latitude=float(state_data.get("latitude", 0)) if state_data.get("latitude") else None,
                    longitude=float(state_data.get("longitude", 0)) if state_data.get("longitude") else None,
                    country_id=country.id
                )
                db.add(state)
                
                # Procesar las ciudades del estado
                cities_data = state_data.get("cities", [])
                for city_data in cities_data:
                    # Crear la ciudad
                    city = City(
                        id=city_data.get("id"),
                        name=city_data.get("name"),
                        latitude=float(city_data.get("latitude", 0)) if city_data.get("latitude") else None,
                        longitude=float(city_data.get("longitude", 0)) if city_data.get("longitude") else None,
                        state_id=state.id
                    )
                    db.add(city)
        
        # Guardar todos los cambios en la base de datos
        db.commit()
        logger.info("Datos de ubicación cargados exitosamente en la base de datos")
    
    except Exception as e:
        db.rollback()
        logger.error(f"Error al cargar los datos de ubicación: {str(e)}")
        raise
