from sqlalchemy import Column, String, Integer, Float, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class Country(Base):
    __tablename__ = "countries"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    iso3 = Column(String(3), nullable=True)
    iso2 = Column(String(2), nullable=True)
    numeric_code = Column(String, nullable=True)
    phonecode = Column(String, nullable=True)
    capital = Column(String, nullable=True)
    currency = Column(String, nullable=True)
    currency_name = Column(String, nullable=True)
    currency_symbol = Column(String, nullable=True)
    tld = Column(String, nullable=True)
    native = Column(String, nullable=True)
    region = Column(String, nullable=True)
    region_id = Column(Integer, nullable=True)
    subregion = Column(String, nullable=True)
    subregion_id = Column(Integer, nullable=True)
    nationality = Column(String, nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    emoji = Column(String, nullable=True)
    emojiU = Column(String, nullable=True)

    # Relaciones
    states = relationship("State", back_populates="country", cascade="all, delete-orphan")


class State(Base):
    __tablename__ = "states"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    state_code = Column(String, nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    type = Column(String, nullable=True)
    
    # Relaciones
    country_id = Column(Integer, ForeignKey("countries.id", ondelete="CASCADE"), nullable=False)
    country = relationship("Country", back_populates="states")
    cities = relationship("City", back_populates="state", cascade="all, delete-orphan")


class City(Base):
    __tablename__ = "cities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    
    # Relaciones
    state_id = Column(Integer, ForeignKey("states.id", ondelete="CASCADE"), nullable=False)
    state = relationship("State", back_populates="cities")
