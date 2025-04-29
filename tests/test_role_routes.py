"""
Test module for role-related routes
"""
import pytest
import uuid
from unittest.mock import patch, MagicMock
from typing import Any
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import settings
from app.api.routes.roles import router as roles_router
from app.services.role import role_service
from app.core.decorators import get_current_user, get_current_active_user
from app.schemas.user import Role as RoleSchema
from app.schemas.user import User as UserSchema
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from app.main import app
from app.core.config import settings

# Custom fixture to create a test client for role routes
@pytest.fixture
def roles_test_client():
    """Create a test client specifically for testing role routes"""
    app = FastAPI()
    
    # Register roles router with correct prefix
    app.include_router(roles_router, prefix=f"{settings.API_V1_STR}/roles", tags=["roles"])
    
    # Create mock user
    mock_user = MagicMock()
    mock_user.id = 1
    mock_user.email = "test@example.com"
    mock_user.is_active = True
    mock_user.first_name = "Test"
    mock_user.last_name = "User"
    mock_user.is_superuser = False
    mock_user.bio = None
    mock_user.profile_picture = None
    mock_user.address = None
    mock_user.country_code = None
    mock_user.country_name = None
    mock_user.state_code = None
    mock_user.state_name = None
    mock_user.city_name = None
    mock_user.city = None
    mock_user.country = None
    mock_user.roles = []
    mock_user.model_dump = lambda u=mock_user: {
        "id": u.id,
        "email": u.email,
        "first_name": u.first_name,
        "last_name": u.last_name,
        "is_active": u.is_active,
        "is_superuser": u.is_superuser,
        "bio": u.bio,
        "profile_picture": u.profile_picture,
        "address": u.address,
        "country_code": u.country_code,
        "country_name": u.country_name,
        "state_code": u.state_code,
        "state_name": u.state_name,
        "city_name": u.city_name,
        "city": u.city,
        "country": u.country,
        "roles": [{"id": r.id, "name": r.name, "description": r.description} for r in u.roles]
    }
    mock_user.dict = lambda u=mock_user: {
        "id": u.id,
        "email": u.email,
        "first_name": u.first_name,
        "last_name": u.last_name,
        "is_active": u.is_active,
        "is_superuser": u.is_superuser,
        "bio": u.bio,
        "profile_picture": u.profile_picture,
        "address": u.address,
        "country_code": u.country_code,
        "country_name": u.country_name,
        "state_code": u.state_code,
        "state_name": u.state_name,
        "city_name": u.city_name,
        "city": u.city,
        "country": u.country,
        "roles": [{"id": r.id, "name": r.name, "description": r.description} for r in u.roles]
    }
    
    # Create mock inactive user
    mock_inactive_user = MagicMock()
    mock_inactive_user.id = 2
    mock_inactive_user.email = "inactive@example.com"
    mock_inactive_user.is_active = False
    mock_inactive_user.first_name = "Inactive"
    mock_inactive_user.last_name = "User"
    mock_inactive_user.is_superuser = False
    mock_inactive_user.bio = None
    mock_inactive_user.profile_picture = None
    mock_inactive_user.address = None
    mock_inactive_user.country_code = None
    mock_inactive_user.country_name = None
    mock_inactive_user.state_code = None
    mock_inactive_user.state_name = None
    mock_inactive_user.city_name = None
    mock_inactive_user.city = None
    mock_inactive_user.country = None
    mock_inactive_user.roles = []
    mock_inactive_user.model_dump = lambda u=mock_inactive_user: {
        "id": u.id,
        "email": u.email,
        "first_name": u.first_name,
        "last_name": u.last_name,
        "is_active": u.is_active,
        "is_superuser": u.is_superuser,
        "bio": u.bio,
        "profile_picture": u.profile_picture,
        "address": u.address,
        "country_code": u.country_code,
        "country_name": u.country_name,
        "state_code": u.state_code,
        "state_name": u.state_name,
        "city_name": u.city_name,
        "city": u.city,
        "country": u.country,
        "roles": [{"id": r.id, "name": r.name, "description": r.description} for r in u.roles]
    }
    mock_inactive_user.dict = lambda u=mock_inactive_user: {
        "id": u.id,
        "email": u.email,
        "first_name": u.first_name,
        "last_name": u.last_name,
        "is_active": u.is_active,
        "is_superuser": u.is_superuser,
        "bio": u.bio,
        "profile_picture": u.profile_picture,
        "address": u.address,
        "country_code": u.country_code,
        "country_name": u.country_name,
        "state_code": u.state_code,
        "state_name": u.state_name,
        "city_name": u.city_name,
        "city": u.city,
        "country": u.country,
        "roles": [{"id": r.id, "name": r.name, "description": r.description} for r in u.roles]
    }
    
    # Create mock roles
    mock_roles = {}
    for i, role_name in enumerate(["admin", "teacher", "student"], start=1):
        role = MagicMock()
        role.id = i  # ID como entero
        role.name = role_name
        role.description = f"{role_name} role"
        # Métodos serializables para FastAPI
        role.model_dump = lambda r=role: {
            "id": r.id,
            "name": r.name,
            "description": r.description
        }
        role.dict = lambda r=role: {
            "id": r.id,
            "name": r.name,
            "description": r.description
        }
        mock_roles[role_name] = role
    
    # Override dependencies
    app.dependency_overrides[get_current_user] = lambda: mock_user
    
    # Create token headers
    token = "test_token"
    token_headers = {"Authorization": f"Bearer {token}"}
    
    # Return client and mocks
    with TestClient(app) as client:
        yield client, mock_user, mock_inactive_user, mock_roles, token_headers
    
    # Clean up
    app.dependency_overrides = {}

class TestRoleRoutesFixed:
    """Tests para las rutas de roles con autenticación correcta"""
    
    @patch('app.api.routes.roles.role_service')
    def test_get_all_roles(self, mock_role_service, roles_test_client):
        """Test para obtener todos los roles (requiere usuario autenticado)"""
        # Get test client and mocks
        client, _, _, mock_roles, token_headers = roles_test_client
        
        # Create role schemas for the mock response
        mock_role_schemas = []
        for key, r in mock_roles.items():
            role_mock = MagicMock()
            role_mock.id = r.id
            role_mock.name = r.name
            role_mock.description = r.description
            role_mock.model_dump = MagicMock(return_value={
                'id': role_mock.id,
                'name': role_mock.name,
                'description': role_mock.description
            })
            mock_role_schemas.append(role_mock)
        
        # Configure the mock service
        mock_role_service.get_all_roles.return_value = mock_role_schemas
        
        # Make the API call
        response = client.get(f"{settings.API_V1_STR}/roles/", headers=token_headers)
        
        # Check response
        assert response.status_code == 200
        assert len(response.json()) == len(mock_roles)
        mock_role_service.get_all_roles.assert_called_once()
    
    @patch('app.api.routes.roles.role_service')
    def test_get_my_roles(self, mock_role_service, roles_test_client):
        """Test para obtener los roles del usuario autenticado"""
        # Get test client and mocks
        client, mock_user, _, mock_roles, token_headers = roles_test_client
        
        # Assign roles to the user
        student_role = mock_roles["student"]
        mock_user.roles = [student_role]
        
        # Make the API call with the /api/v1 prefix
        response = client.get(f"{settings.API_V1_STR}/roles/me", headers=token_headers)
        
        # Assertions
        assert response.status_code == 200
        response_data = response.json()
        assert isinstance(response_data, list)
        assert len(response_data) > 0
    
    @patch('app.api.routes.roles.role_service')
    def test_add_role_to_me(self, mock_role_service, roles_test_client):
        """Test para que un usuario se agregue un rol a sí mismo"""
        # Get test client and mocks
        client, mock_user, _, mock_roles, token_headers = roles_test_client
        
        # Prepare test data
        role_name = "teacher"
        teacher_role = mock_roles[role_name]
        
        # Create a mock user with the role added (the result to be returned by the service)
        mock_user_with_role = MagicMock()
        mock_user_with_role.id = mock_user.id
        mock_user_with_role.email = mock_user.email
        mock_user_with_role.is_active = True
        mock_user_with_role.first_name = "Test"
        mock_user_with_role.last_name = "User"
        mock_user_with_role.is_superuser = False
        mock_user_with_role.bio = None
        mock_user_with_role.profile_picture = None
        mock_user_with_role.address = None
        mock_user_with_role.country_code = None
        mock_user_with_role.country_name = None
        mock_user_with_role.state_code = None
        mock_user_with_role.state_name = None
        mock_user_with_role.city_name = None
        mock_user_with_role.city = None
        mock_user_with_role.country = None
        mock_user_with_role.roles = [teacher_role]
        
        # Setup user serialization
        user_data = {
            "id": mock_user_with_role.id,
            "email": mock_user_with_role.email,
            "first_name": mock_user_with_role.first_name,
            "last_name": mock_user_with_role.last_name,
            "is_active": mock_user_with_role.is_active,
            "is_superuser": mock_user_with_role.is_superuser,
            "bio": None,
            "profile_picture": None,
            "address": None,
            "country_code": None,
            "country_name": None,
            "state_code": None,
            "state_name": None,
            "city_name": None,
            "city": None,
            "country": None,
            "roles": [{
                "id": teacher_role.id,
                "name": teacher_role.name,
                "description": teacher_role.description
            }]
        }
        mock_user_with_role.model_dump = MagicMock(return_value=user_data)
        mock_user_with_role.dict = MagicMock(return_value=user_data)
        
        # Configure the mock service
        mock_role_service.add_role_to_user.return_value = mock_user_with_role
        
        # Make the API call with the /api/v1 prefix
        response = client.post(f"{settings.API_V1_STR}/roles/me/roles/{role_name}", headers=token_headers)
        
        # Check response
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["id"] == mock_user.id
        assert response_data["email"] == mock_user.email
        assert any(role['name'] == role_name for role in response_data['roles'])
        mock_role_service.add_role_to_user.assert_called_once()
    
    @patch('app.api.routes.roles.role_service')
    def test_add_role_to_me_invalid_role(self, mock_role_service, roles_test_client):
        """Test para que un usuario se agregue un rol inválido a sí mismo"""
        # Get test client and mocks
        client, mock_user, _, _, token_headers = roles_test_client
        
        # Prepare test data - an invalid role name
        invalid_role_name = "invalid-role"
        
        # Make the API call with the /api/v1 prefix
        response = client.post(f"{settings.API_V1_STR}/roles/me/roles/{invalid_role_name}", headers=token_headers)
        
        # Assertions
        assert response.status_code == 400
        assert "Solo puedes agregarte los roles de profesor o estudiante" in response.json()['detail']
        mock_role_service.add_role_to_user.assert_not_called()



def test_add_role_to_me_inactive_user():
    from unittest.mock import MagicMock
    from app.api.routes import roles as roles_router
    client = TestClient(app)
    role_name = "teacher"

    # Usuario inactivo con solo primitivos
    inactive_user = MagicMock()
    inactive_user.id = 123
    inactive_user.email = "inactive@example.com"
    inactive_user.first_name = "Inactive"
    inactive_user.last_name = "User"
    inactive_user.is_active = False
    inactive_user.is_superuser = False
    inactive_user.bio = None
    inactive_user.profile_picture = None
    inactive_user.address = None
    inactive_user.country_code = None
    inactive_user.country_name = None
    inactive_user.state_code = None
    inactive_user.state_name = None
    inactive_user.city_name = None
    inactive_user.city = None
    inactive_user.country = None
    inactive_user.roles = []
    inactive_user.model_dump = lambda: {
        "id": 123,
        "email": "inactive@example.com",
        "first_name": "Inactive",
        "last_name": "User",
        "is_active": False,
        "is_superuser": False,
        "bio": None,
        "profile_picture": None,
        "address": None,
        "country_code": None,
        "country_name": None,
        "state_code": None,
        "state_name": None,
        "city_name": None,
        "city": None,
        "country": None,
        "roles": []
    }
    inactive_user.dict = inactive_user.model_dump

    # Sobrescribe la dependencia para que el endpoint reciba el mock
    from app.core import decorators
    app.dependency_overrides = {}
    app.dependency_overrides[decorators.get_current_user] = lambda: inactive_user

    response = client.post(
        f"{settings.API_V1_STR}/roles/me/roles/{role_name}"
    )
    assert response.status_code == 400
    assert "activo" in response.json()["detail"]

    # Limpia overrides para no afectar otros tests
    app.dependency_overrides = {}
