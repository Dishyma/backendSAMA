from typing import Optional
from pydantic import BaseModel


class CountryModel(BaseModel):
    id: int
    name: str
    iso2: str
    iso3: Optional[str] = None
    phone_code: Optional[str] = None
    capital: Optional[str] = None
    currency: Optional[str] = None
    native: Optional[str] = None
    emoji: Optional[str] = None
    emojiU: Optional[str] = None


class StateModel(BaseModel):
    id: int
    name: str
    country_id: int
    country_code: str
    state_code: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class CityModel(BaseModel):
    id: int
    name: str
    state_id: int
    state_code: Optional[str] = None
    country_id: int
    country_code: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class GeocodingResult(BaseModel):
    """Modelo para el resultado de la geocodificación de una dirección"""
    address: str
    latitude: float
    longitude: float
    place_id: Optional[str] = None
