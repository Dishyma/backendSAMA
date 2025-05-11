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
    Get a list of all countries.
    
    Returns a list of countries with their basic information.
    Requires authentication but accessible to all authenticated users.
    """
    try:
        return location_service.get_all_countries(db)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/countries/{country_code}", response_model=CountryModel)
def get_country(country_code: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Get detailed information about a specific country.
    
    Returns complete information about a country using its ISO2 code.
    Requires authentication but accessible to all authenticated users.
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
    Get all states/departments of a country.
    
    Returns a list of all states or departments for the specified country.
    Requires authentication but accessible to all authenticated users.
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
    Get detailed information about a specific state/department.
    
    Returns complete information about a state/department using country and state codes.
    Requires authentication but accessible to all authenticated users.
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
    Get all cities in a country.
    
    Returns a list of all cities in the specified country.
    Requires authentication but accessible to all authenticated users.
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
    Get all cities in a specific state/department.
    
    Returns a list of all cities in the specified state/department.
    Requires authentication but accessible to all authenticated users.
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
    Search for cities by name.
    
    Returns a list of cities matching the search query.
    Optional filters:
    - country_code: Filter by specific country
    - state_code: Filter by specific state (requires country_code)
    
    Requires authentication but accessible to all authenticated users.
    Minimum query length: 2 characters.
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
    Get detailed information about a country by its ID.
    
    Returns complete information about a country using its database ID.
    Requires authentication but accessible to all authenticated users.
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
    Get detailed information about a state/department by its ID.
    
    Returns complete information about a state/department using its database ID.
    Requires authentication but accessible to all authenticated users.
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
    Get all states/departments in a country by country ID.
    
    Returns a list of all states/departments for the specified country ID.
    Requires authentication but accessible to all authenticated users.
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
    Get all cities in a state/department by state ID.
    
    Returns a list of all cities in the specified state/department ID.
    Requires authentication but accessible to all authenticated users.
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
    Convert an address into geographic coordinates.
    
    Returns latitude and longitude for the given address.
    This endpoint should be used before creating or updating classes
    to obtain the coordinates for the class location.
    
    Requires authentication but accessible to all authenticated users.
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


@router.get("/reverse-geocode", response_model=GeocodingResult)
def reverse_geocode(
    latitude: float = Query(..., title="Latitud", description="Latitud del punto a convertir en dirección"),
    longitude: float = Query(..., title="Longitud", description="Longitud del punto a convertir en dirección"),
    current_user: User = Depends(get_current_user),
):
    """
    Convert geographic coordinates into an address.
    
    Returns the address corresponding to the given latitude and longitude.
    This endpoint can be used to obtain the address of a specific location on the map.
    
    Requires authentication but accessible to all authenticated users.
    """
    try:
        result = location_service.reverse_geocode(latitude, longitude)
        if not result:
            raise HTTPException(status_code=404, detail="No se pudo obtener la dirección para las coordenadas proporcionadas")
        return result
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
