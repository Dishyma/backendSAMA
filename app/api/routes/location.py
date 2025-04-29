from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, Depends
from sqlalchemy.orm import Session

from app.core.decorators import get_db, get_current_user
from app.services.location import location_service
from app.schemas.location import CountryModel, StateModel, CityModel, GeocodingResult
from app.models.user import User

router = APIRouter()


@router.get("/countries", response_model=List[CountryModel])
def get_countries(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Obtiene la lista de todos los países.
    """
    try:
        return location_service.get_all_countries(db)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/countries/{country_code}", response_model=CountryModel)
def get_country(country_code: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Obtiene la información de un país específico por su código ISO2.
    """
    try:
        return location_service.get_country(db, country_code)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/countries/{country_code}/states", response_model=List[StateModel])
def get_states(country_code: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Obtiene la lista de estados/departamentos de un país.
    """
    try:
        return location_service.get_states_by_country(db, country_code)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/countries/{country_code}/states/{state_code}", response_model=StateModel)
def get_state(
    country_code: str,
    state_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Obtiene la información de un estado/departamento específico.
    """
    try:
        return location_service.get_state(db, country_code, state_code)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/countries/{country_code}/cities", response_model=List[CityModel])
def get_cities_by_country(country_code: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Obtiene la lista de ciudades de un país.
    """
    try:
        return location_service.get_cities_by_country(db, country_code)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/countries/{country_code}/states/{state_code}/cities", response_model=List[CityModel])
def get_cities_by_state(
    country_code: str,
    state_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Obtiene la lista de ciudades de un estado/departamento específico.
    """
    try:
        return location_service.get_cities_by_state(db, country_code, state_code)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cities/search", response_model=List[CityModel])
def search_cities(
    query: str = Query(..., min_length=2),
    country_code: Optional[str] = None,
    state_code: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Busca ciudades por nombre, opcionalmente filtradas por país o estado.
    """
    try:
        country_id = None
        state_id = None
        
        if country_code:
            country = location_service.get_country(db, country_code)
            country_id = country.id
            
            if state_code:
                state = location_service.get_state(db, country_code, state_code)
                state_id = state.id
        
        return location_service.search_cities(db, query, country_id, state_id)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/countries/id/{country_id}", response_model=CountryModel)
def get_country_by_id(country_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Obtiene la información de un país específico por su ID.
    """
    try:
        return location_service.get_country_by_id(db, country_id)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/states/id/{state_id}", response_model=StateModel)
def get_state_by_id(state_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Obtiene la información de un estado/departamento específico por su ID.
    """
    try:
        return location_service.get_state_by_id(db, state_id)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/states/country/{country_id}", response_model=List[StateModel])
def get_states_by_country_id(country_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Obtiene la lista de estados/departamentos de un país por su ID.
    """
    try:
        return location_service.get_states_by_country_id(db, country_id)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cities/state/{state_id}", response_model=List[CityModel])
def get_cities_by_state_id(state_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Obtiene la lista de ciudades de un estado/departamento por su ID.
    """
    try:
        return location_service.get_cities_by_state_id(db, state_id)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/geocode", response_model=GeocodingResult)
def geocode_address(
    address: str = Query(..., title="Dirección a geocodificar"),
    current_user: User = Depends(get_current_user),
):
    """
    Convierte una dirección en coordenadas geográficas (latitud y longitud).
    Este endpoint debe usarse antes de crear o actualizar clases para obtener las coordenadas.
    """
    try:
        result = location_service.geocode_address(address)
        if not result:
            raise HTTPException(status_code=404, detail="No se pudo geocodificar la dirección")
        return result
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
