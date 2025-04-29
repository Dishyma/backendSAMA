import pytest
import sys
import os
from unittest.mock import Mock, MagicMock, patch
from sqlalchemy.orm import Session
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.models.user import User, UserRole
from app.models.role import Role
from app.models.location import Country, State, City
from app.schemas.location import CountryModel, StateModel, CityModel 
from app.schemas.user import User as UserSchema, Role as RoleSchema 
from app.core.config import settings
from jose import jwt
from datetime import datetime, timedelta
import uuid
import json
from typing import Dict, Any, Generator, List

# Set the PostgreSQL connection string before importing SQLAlchemy-dependent modules
os.environ["DATABASE_URL"] = "postgresql://testuser:testpass@localhost:5432/testdb"

# Apply core database patches before app imports
_db_patches = [
    patch('sqlalchemy.create_engine'),
    patch('sqlalchemy.orm.sessionmaker'),
    patch('app.core.database.Base.metadata.create_all'),
    patch('app.core.database.SessionLocal'),
]

# Start patches
for p in _db_patches:
    p.start()

# Now we can safely import from the app
from app.api import deps
from app.core.config import settings
from app.core.security import create_access_token, verify_password, get_password_hash
from app.core import decorators
from tests.test_db_patch import apply_test_patches, teardown_patches

# --- Database/App fixtures ---
@pytest.fixture(scope="session")
def app():
    """Crea una aplicación FastAPI para pruebas"""
    from app.main import app
    from app.api import deps
    from app.core import decorators
    from tests.test_config import setup_test_app
    
    # Setup basic app configuration with proper route prefixes
    app = setup_test_app(app)
    
    # Create a properly configured mock session for database interactions
    mock_session = MagicMock()
    
    # Configure the mock to handle method chaining
    # Return self for all query builder methods
    for method_name in ['query', 'filter', 'filter_by', 'join', 'options', 'group_by', 'order_by', 'limit', 'offset']:
        method_mock = MagicMock()
        method_mock.return_value = mock_session
        setattr(mock_session, method_name, method_mock)
    
    # Configure result methods
    mock_session.first.return_value = None
    mock_session.all.return_value = []
    mock_session.count.return_value = 0
    mock_session.get.return_value = None
    
    # Configure modification methods
    mock_session.add.return_value = None
    mock_session.delete.return_value = None
    mock_session.commit.return_value = None
    mock_session.refresh.return_value = None
    mock_session.flush.return_value = None
    
    # Override dependencies
    def override_get_db():
        yield mock_session
    
    # Create default mock users for auth overrides
    default_user = MagicMock()
    default_user.id = 1
    default_user.email = "user@example.com"
    default_user.is_active = True
    default_user.roles = []
    
    default_admin = MagicMock()
    default_admin.id = 2
    default_admin.email = "admin@example.com"
    default_admin.is_active = True
    admin_role = MagicMock()
    admin_role.name = "admin"
    default_admin.roles = [admin_role]
    
    def override_get_current_user():
        # Will be overridden in specific tests
        return default_user
    
    def override_get_current_admin_user():
        # Will be overridden in specific tests
        return default_admin
    
    app.dependency_overrides[deps.get_db] = override_get_db
    app.dependency_overrides[decorators.get_current_user] = override_get_current_user
    app.dependency_overrides[decorators.get_current_admin_user] = override_get_current_admin_user
    
    return app

@pytest.fixture(scope="function")
def patches():
    patches_list = apply_test_patches()
    yield patches_list
    teardown_patches(patches_list)

@pytest.fixture(scope="function")
def client(app):
    with TestClient(app) as c:
        yield c

@pytest.fixture(scope="function")
def db_session():
    mock_session = MagicMock(spec=Session)
    mock_session.query.return_value.filter.return_value.first.return_value = None 
    mock_session.query.return_value.filter.return_value.all.return_value = []
    mock_session.query.return_value.all.return_value = []
    mock_session.add.return_value = None
    mock_session.commit.return_value = None
    mock_session.refresh.return_value = None
    mock_session.delete.return_value = None
    return mock_session

@pytest.fixture(scope="function")
def mock_user(mock_roles):
    user = MagicMock(spec=User) 
    user.id = 1
    user.email = "test@example.com"
    user.first_name = "Test"
    user.last_name = "User"
    user.hashed_password = "hashed_password"
    user.is_active = True
    user.is_superuser = False
    user.roles = [mock_roles["teacher"], mock_roles["student"]] 
    user.verification_token = "some_token"
    user.profile_picture_url = None
    
    user_schema_dict = {
        'id': user.id,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'is_active': user.is_active,
        'is_superuser': user.is_superuser,
        'profile_picture_url': user.profile_picture_url,
        'roles': [ 
            MagicMock(spec=RoleSchema, id=r.id, name=r.name, description=r.description) 
            for r in user.roles
        ]
    }
    user.model_dump = MagicMock(return_value=user_schema_dict)
    user.configure_mock(**user_schema_dict)
    return user

@pytest.fixture(scope="function")
def mock_admin_user(mock_roles):
    user = MagicMock(spec=User)
    user.id = 99
    user.email = "admin@example.com"
    user.first_name = "Admin"
    user.last_name = "User"
    user.hashed_password = "hashed_password"
    user.is_active = True
    user.is_superuser = True
    user.roles = [mock_roles["admin"]]
    user.verification_token = "admin_token"
    user.profile_picture_url = None
    
    user_schema_dict = {
        'id': user.id,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'is_active': user.is_active,
        'is_superuser': user.is_superuser,
        'profile_picture_url': user.profile_picture_url,
        'roles': [
            MagicMock(spec=RoleSchema, id=r.id, name=r.name, description=r.description)
            for r in user.roles
        ]
    }
    user.model_dump = MagicMock(return_value=user_schema_dict)
    user.configure_mock(**user_schema_dict)
    return user

@pytest.fixture(scope="function")
def mock_roles():
    admin_role = MagicMock(spec=Role)
    admin_role.id = 1
    admin_role.name = "admin"
    admin_role.description = "Administrator role"
    
    teacher_role = MagicMock(spec=Role)
    teacher_role.id = 2
    teacher_role.name = "teacher"
    teacher_role.description = "Teacher role"
    
    student_role = MagicMock(spec=Role)
    student_role.id = 3
    student_role.name = "student"
    student_role.description = "Student role"
    
    for role in [admin_role, teacher_role, student_role]:
        role_dict = {'id': role.id, 'name': role.name, 'description': role.description}
        role.model_dump = MagicMock(return_value=role_dict)
        role.configure_mock(**role_dict)
        
    return {"admin": admin_role, "teacher": teacher_role, "student": student_role}

@pytest.fixture(scope="function")
def mock_inactive_user(mock_roles):
    user = MagicMock(spec=User)
    user.id = 2
    user.email = "inactive@example.com"
    user.first_name = "Inactive"
    user.last_name = "User"
    user.hashed_password = "hashed_password"
    user.is_active = False
    user.is_superuser = False
    user.roles = []
    user.verification_token = "some_token"
    user.profile_picture_url = None
    
    user_schema_dict = {
        'id': user.id,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'is_active': user.is_active,
        'is_superuser': user.is_superuser,
        'profile_picture_url': user.profile_picture_url,
        'roles': []
    }
    user.model_dump = MagicMock(return_value=user_schema_dict)
    user.configure_mock(**user_schema_dict)
    return user

@pytest.fixture(scope="function")
def mock_locations():
    country_db = MagicMock(spec=Country)
    country_db.id = 1
    country_db.name = "Colombia"
    country_db.iso2 = "CO"
    country_db.iso3 = "COL"
    country_db.phone_code = "+57"
    country_db.phonecode = "+57"  # Both forms for compatibility needed by the service
    country_db.capital = "Bogota"
    country_db.currency = "COP"
    country_db.native = "Colombia"
    country_db.emoji = "🇨🇴"
    country_db.emojiU = "U+1F1E8 U+1F1F4"
    
    state_db = MagicMock(spec=State)
    state_db.id = 1
    state_db.name = "Antioquia"
    state_db.country_id = 1
    state_db.country = country_db
    state_db.iso2 = "CO-ANT"
    state_db.state_code = "ANT"
    state_db.latitude = 6.2530408
    state_db.longitude = -75.5645737
    
    city_db = MagicMock(spec=City)
    city_db.id = 1
    city_db.name = "Medellin"
    city_db.state_id = 1
    city_db.country_id = 1
    city_db.state = state_db
    city_db.country = country_db
    city_db.latitude = 6.2530408
    city_db.longitude = -75.5645737

    country_schema = MagicMock(spec=CountryModel)
    country_schema_dict = {
        'id': country_db.id, 
        'name': country_db.name, 
        'iso2': country_db.iso2,
        'iso3': country_db.iso3,
        'phone_code': country_db.phone_code, 
        'capital': country_db.capital,     
        'currency': country_db.currency,
        'native': country_db.native,
        'emoji': country_db.emoji,
        'emojiU': country_db.emojiU
    }
    country_schema.configure_mock(**country_schema_dict)
    country_schema.dict = MagicMock(return_value=country_schema_dict)

    state_schema = MagicMock(spec=StateModel)
    state_schema_dict = {
        'id': state_db.id, 
        'name': state_db.name, 
        'country_id': state_db.country_id,
        'country_code': country_db.iso2,
        'state_code': state_db.state_code,
        'latitude': state_db.latitude,
        'longitude': state_db.longitude,
        'country': country_schema 
    }
    state_schema.configure_mock(**state_schema_dict)
    state_schema.dict = MagicMock(return_value=state_schema_dict)

    city_schema = MagicMock(spec=CityModel)
    city_schema_dict = {
        'id': city_db.id, 
        'name': city_db.name, 
        'state_id': city_db.state_id,
        'state_code': state_db.state_code,
        'country_id': city_db.country_id,
        'country_code': country_db.iso2,
        'latitude': city_db.latitude,
        'longitude': city_db.longitude,
        'state': state_schema,  
        'country': country_schema 
    }
    city_schema.configure_mock(**city_schema_dict)
    city_schema.dict = MagicMock(return_value=city_schema_dict)

    return {"country": country_schema, "state": state_schema, "city": city_schema}

def create_token(user_id: int) -> str:
    expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    now = datetime.utcnow()
    expire = now + expires_delta
    to_encode = {"exp": expire.timestamp(), "nbf": now.timestamp(), "sub": str(user_id)}
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

@pytest.fixture
def token_headers(mock_user):
    """Genera headers con token de autenticación para un usuario"""
    # Fix the parameters to match security.py implementation
    access_token = create_access_token(
        subject=str(mock_user.id),
        expires_delta=timedelta(minutes=30)
    )
    return {"Authorization": f"Bearer {access_token}"}

@pytest.fixture
def setup_auth_mocks(app, mock_user):
    """Configure test client to use mock auth dependencies"""
    # This helper fixture can be used to inject mock_user into endpoints
    from app.core import decorators
    # Store original function references
    original_get_user = app.dependency_overrides.get(decorators.get_current_user, None)
    
    # Create a custom override that returns the mock_user
    def custom_get_current_user():
        return mock_user
    
    # Override get_current_user to return our mock user
    app.dependency_overrides[decorators.get_current_user] = custom_get_current_user
    
    yield
    
    # Restore original dependencies
    if original_get_user is not None:
        app.dependency_overrides[decorators.get_current_user] = original_get_user
    else:
        app.dependency_overrides.pop(decorators.get_current_user, None)

@pytest.fixture
def admin_token_headers(mock_admin_user):
    """Genera headers con token de autenticación para un usuario admin"""
    # Fix the parameters to match security.py implementation
    access_token = create_access_token(
        subject=str(mock_admin_user.id),
        expires_delta=timedelta(minutes=30)
    )
    return {"Authorization": f"Bearer {access_token}"}
