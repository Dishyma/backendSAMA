import pytest
from unittest.mock import Mock, patch, MagicMock
from fastapi import HTTPException

from app.repositories.location import LocationRepository
from app.services.location import LocationService
from app.models.location import Country, State, City
from app.schemas.location import CountryModel, StateModel, CityModel

class TestLocationRepository:
    """Tests para el repositorio de ubicaciones"""
    
    def test_get_all_countries(self, db_session, mock_locations):
        """Test para obtener todos los países"""
        # Configurar el mock
        db_session.query.return_value.all.return_value = [mock_locations["country"]]
        
        # Ejecutar la función a probar
        repo = LocationRepository()
        countries = repo.get_all_countries(db_session)
        
        # Verificar el resultado
        assert len(countries) == 1
        assert countries[0] == mock_locations["country"]
        db_session.query.assert_called_once()
        db_session.query.return_value.all.assert_called_once()
    
    def test_get_country_by_code(self, db_session, mock_locations):
        """Test para obtener un país por su código ISO2"""
        # Configurar el mock
        db_session.query.return_value.filter.return_value.first.return_value = mock_locations["country"]
        
        # Ejecutar la función a probar
        repo = LocationRepository()
        country = repo.get_country_by_code(db_session, "CO")
        
        # Verificar el resultado
        assert country == mock_locations["country"]
        db_session.query.assert_called_once()
        db_session.query.return_value.filter.assert_called_once()
    
    def test_get_country_by_id(self, db_session, mock_locations):
        """Test para obtener un país por su ID"""
        # Configurar el mock
        db_session.query.return_value.filter.return_value.first.return_value = mock_locations["country"]
        
        # Ejecutar la función a probar
        repo = LocationRepository()
        country = repo.get_country_by_id(db_session, 1)
        
        # Verificar el resultado
        assert country == mock_locations["country"]
        db_session.query.assert_called_once()
        db_session.query.return_value.filter.assert_called_once()
    
    def test_get_states_by_country_id(self, db_session, mock_locations):
        """Test para obtener todos los estados de un país"""
        # Configurar el mock
        db_session.query.return_value.filter.return_value.all.return_value = [mock_locations["state"]]
        
        # Ejecutar la función a probar
        repo = LocationRepository()
        states = repo.get_states_by_country_id(db_session, 1)
        
        # Verificar el resultado
        assert len(states) == 1
        assert states[0] == mock_locations["state"]
        db_session.query.assert_called_once()
        db_session.query.return_value.filter.assert_called_once()
    
    def test_get_state_by_codes(self, db_session, mock_locations):
        """Test para obtener un estado por el ID del país y el código del estado"""
        # Configurar el mock
        db_session.query.return_value.filter.return_value.first.return_value = mock_locations["state"]
        
        # Ejecutar la función a probar
        repo = LocationRepository()
        state = repo.get_state_by_codes(db_session, 1, "ANT")
        
        # Verificar el resultado
        assert state == mock_locations["state"]
        db_session.query.assert_called_once()
        db_session.query.return_value.filter.assert_called_once()
    
    def test_get_state_by_id(self, db_session, mock_locations):
        """Test para obtener un estado por su ID"""
        # Configurar el mock
        db_session.query.return_value.filter.return_value.first.return_value = mock_locations["state"]
        
        # Ejecutar la función a probar
        repo = LocationRepository()
        state = repo.get_state_by_id(db_session, 1)
        
        # Verificar el resultado
        assert state == mock_locations["state"]
        db_session.query.assert_called_once()
        db_session.query.return_value.filter.assert_called_once()
    
    def test_get_cities_by_state_id(self, db_session, mock_locations):
        """Test para obtener todas las ciudades de un estado"""
        # Configurar el mock
        db_session.query.return_value.filter.return_value.all.return_value = [mock_locations["city"]]
        
        # Ejecutar la función a probar
        repo = LocationRepository()
        cities = repo.get_cities_by_state_id(db_session, 1)
        
        # Verificar el resultado
        assert len(cities) == 1
        assert cities[0] == mock_locations["city"]
        db_session.query.assert_called_once()
        db_session.query.return_value.filter.assert_called_once()
    
    def test_get_cities_by_state_ids(self, db_session, mock_locations):
        """Test para obtener todas las ciudades de varios estados"""
        # Configurar el mock
        db_session.query.return_value.filter.return_value.all.return_value = [mock_locations["city"]]
        
        # Ejecutar la función a probar
        repo = LocationRepository()
        cities = repo.get_cities_by_state_ids(db_session, [1, 2])
        
        # Verificar el resultado
        assert len(cities) == 1
        assert cities[0] == mock_locations["city"]
        db_session.query.assert_called_once()
        db_session.query.return_value.filter.assert_called_once()
    
    def test_get_city_by_id(self, db_session, mock_locations):
        """Test para obtener una ciudad por su ID"""
        # Configurar el mock
        db_session.query.return_value.filter.return_value.first.return_value = mock_locations["city"]
        
        # Ejecutar la función a probar
        repo = LocationRepository()
        city = repo.get_city_by_id(db_session, 1)
        
        # Verificar el resultado
        assert city == mock_locations["city"]
        db_session.query.assert_called_once()
        db_session.query.return_value.filter.assert_called_once()
    
    def test_search_cities_by_name(self, db_session, mock_locations):
        """Test para buscar ciudades por nombre"""
        # Configurar el mock
        db_session.query.return_value.filter.return_value.all.return_value = [mock_locations["city"]]
        
        # Ejecutar la función a probar
        repo = LocationRepository()
        cities = repo.search_cities_by_name(db_session, "Med")
        
        # Verificar el resultado
        assert len(cities) == 1
        assert cities[0] == mock_locations["city"]
        db_session.query.assert_called_once()
        db_session.query.return_value.filter.assert_called_once()
    
    def test_search_cities_by_name_with_state_ids(self, db_session, mock_locations):
        """Test para buscar ciudades por nombre filtradas por estados"""
        # Configurar el mock
        db_session.query.return_value.filter.return_value.filter.return_value.all.return_value = [mock_locations["city"]]
        
        # Ejecutar la función a probar
        repo = LocationRepository()
        cities = repo.search_cities_by_name(db_session, "Med", [1])
        
        # Verificar el resultado
        assert len(cities) == 1
        assert cities[0] == mock_locations["city"]
        db_session.query.assert_called_once()


class TestLocationService:
    """Tests para el servicio de ubicaciones"""
    
    @patch('app.services.location.location_repository')
    def test_get_all_countries(self, mock_repo, db_session, mock_locations):
        """Test para obtener todos los países"""
        # Configurar el mock
        mock_repo.get_all_countries.return_value = [mock_locations["country"]]
        
        # Ejecutar la función a probar
        service = LocationService()
        countries = service.get_all_countries(db_session)
        
        # Verificar el resultado
        assert len(countries) == 1
        assert isinstance(countries[0], CountryModel)
        assert countries[0].name == mock_locations["country"].name
        assert countries[0].iso2 == mock_locations["country"].iso2
        mock_repo.get_all_countries.assert_called_once_with(db_session)
    
    @patch('app.services.location.location_repository')
    def test_get_country(self, mock_repo, db_session, mock_locations):
        """Test para obtener un país específico por su código ISO2"""
        # Configurar el mock
        mock_repo.get_country_by_code.return_value = mock_locations["country"]
        
        # Ejecutar la función a probar
        service = LocationService()
        country = service.get_country(db_session, "CO")
        
        # Verificar el resultado
        assert isinstance(country, CountryModel)
        assert country.name == mock_locations["country"].name
        assert country.iso2 == mock_locations["country"].iso2
        mock_repo.get_country_by_code.assert_called_once_with(db_session, "CO")
    
    @patch('app.services.location.location_repository')
    def test_get_country_not_found(self, mock_repo, db_session):
        """Test para obtener un país que no existe"""
        # Configurar el mock
        mock_repo.get_country_by_code.return_value = None
        
        # Ejecutar la función a probar y verificar que lanza la excepción
        service = LocationService()
        with pytest.raises(HTTPException) as excinfo:
            service.get_country(db_session, "XX")
        
        # Verificar el resultado
        assert excinfo.value.status_code == 404
        assert "País no encontrado" in str(excinfo.value.detail)
        mock_repo.get_country_by_code.assert_called_once_with(db_session, "XX")
    
    @patch('app.services.location.location_repository')
    def test_get_states_by_country(self, mock_repo, db_session, mock_locations):
        """Test para obtener todos los estados de un país"""
        # Configurar el mock
        mock_repo.get_country_by_code.return_value = mock_locations["country"]
        mock_repo.get_states_by_country_id.return_value = [mock_locations["state"]]
        
        # Ejecutar la función a probar
        service = LocationService()
        states = service.get_states_by_country(db_session, "CO")
        
        # Verificar el resultado
        assert len(states) == 1
        assert isinstance(states[0], StateModel)
        assert states[0].name == mock_locations["state"].name
        assert states[0].state_code == mock_locations["state"].state_code
        mock_repo.get_country_by_code.assert_called_once_with(db_session, "CO")
        mock_repo.get_states_by_country_id.assert_called_once_with(db_session, mock_locations["country"].id)
    
    @patch('app.services.location.location_repository')
    def test_get_cities_by_state(self, mock_repo, db_session, mock_locations):
        """Test para obtener todas las ciudades de un estado"""
        # Configurar el mock
        mock_repo.get_country_by_code.return_value = mock_locations["country"]
        mock_repo.get_state_by_codes.return_value = mock_locations["state"]
        mock_repo.get_cities_by_state_id.return_value = [mock_locations["city"]]
        
        # Ejecutar la función a probar
        service = LocationService()
        cities = service.get_cities_by_state(db_session, "CO", "ANT")
        
        # Verificar el resultado
        assert len(cities) == 1
        assert isinstance(cities[0], CityModel)
        assert cities[0].name == mock_locations["city"].name
        mock_repo.get_country_by_code.assert_called_once_with(db_session, "CO")
        mock_repo.get_state_by_codes.assert_called_once_with(db_session, mock_locations["country"].id, "ANT")
        mock_repo.get_cities_by_state_id.assert_called_once_with(db_session, mock_locations["state"].id)
    
    @patch('app.services.location.location_repository')
    def test_search_cities(self, mock_repo, db_session, mock_locations):
        """Test para buscar ciudades por nombre"""
        # Configurar el mock
        mock_repo.search_cities_by_name.return_value = [mock_locations["city"]]
        
        # Ejecutar la función a probar
        service = LocationService()
        cities = service.search_cities(db_session, "Med")
        
        # Verificar el resultado
        assert len(cities) == 1
        assert isinstance(cities[0], CityModel)
        assert cities[0].name == mock_locations["city"].name
        mock_repo.search_cities_by_name.assert_called_once_with(db_session, "Med", None)
    
    @patch('app.services.location.location_repository')
    def test_search_cities_with_country_filter(self, mock_repo, db_session, mock_locations):
        """Test para buscar ciudades por nombre filtradas por país"""
        # Configurar el mock
        mock_repo.get_states_by_country_id.return_value = [mock_locations["state"]]
        mock_repo.search_cities_by_name.return_value = [mock_locations["city"]]
        
        # Ejecutar la función a probar
        service = LocationService()
        cities = service.search_cities(db_session, "Med", country_id=1)
        
        # Verificar el resultado
        assert len(cities) == 1
        assert isinstance(cities[0], CityModel)
        assert cities[0].name == mock_locations["city"].name
        mock_repo.get_states_by_country_id.assert_called_once_with(db_session, 1)
        mock_repo.search_cities_by_name.assert_called_once_with(db_session, "Med", [mock_locations["state"].id])
    
    @patch('app.services.location.location_repository')
    def test_search_cities_with_state_filter(self, mock_repo, db_session, mock_locations):
        """Test para buscar ciudades por nombre filtradas por estado"""
        # Configurar el mock
        mock_repo.search_cities_by_name.return_value = [mock_locations["city"]]
        
        # Ejecutar la función a probar
        service = LocationService()
        cities = service.search_cities(db_session, "Med", state_id=1)
        
        # Verificar el resultado
        assert len(cities) == 1
        assert isinstance(cities[0], CityModel)
        assert cities[0].name == mock_locations["city"].name
        mock_repo.search_cities_by_name.assert_called_once_with(db_session, "Med", [1])
