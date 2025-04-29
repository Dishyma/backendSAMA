"""
Test module for the change password functionality
"""
import pytest
from unittest.mock import patch, MagicMock
from fastapi import FastAPI, Depends, APIRouter, Body, HTTPException
from fastapi.testclient import TestClient

from app.core.config import settings
from app.api.routes.auth import router as auth_router
from app.models.user import User as UserModel
from app.core.decorators import get_current_user
from app.services.auth import auth_service

# Create a test fixture for a dedicated test client
@pytest.fixture
def auth_test_client():
    app = FastAPI()
    
    # Register auth router with correct prefix
    app.include_router(auth_router, prefix=f"{settings.API_V1_STR}/auth", tags=["auth"])
    
    # Create mock user
    mock_user = MagicMock()
    mock_user.id = 1
    mock_user.email = "test@example.com"
    mock_user.is_active = True
    mock_user.hashed_password = "hashed_password"
    
    # Create mock for auth_service
    mock_auth_service = MagicMock()
    
    # Override dependencies
    app.dependency_overrides[get_current_user] = lambda: mock_user
    
    # Return client and mocks for test use
    with TestClient(app) as client:
        yield client, mock_user, mock_auth_service
    
    # Clean up
    app.dependency_overrides = {}

class TestChangePasswordRoutes:
    """Tests para las rutas de cambio de contraseña que requieren autenticación"""
    
    @patch('app.api.routes.auth.auth_service')
    def test_change_password_route(self, mock_auth_svc, auth_test_client):
        """Test para cambiar la contraseña exitosamente"""
        # Get test client and mocks
        client, mock_user, _ = auth_test_client
        
        # Configure auth service mock
        mock_auth_svc.authenticate.return_value = mock_user  # Successful authentication
        mock_auth_svc.change_password.return_value = mock_user
        
        # Create token headers
        token = "test_token"
        token_headers = {"Authorization": f"Bearer {token}"}
        
        # Make request with the /api/v1 prefix
        response = client.post(
            "/api/v1/auth/change-password/", 
            json={
                "current_password": "password123",
                "new_password": "new_secure_password"
            },
            headers=token_headers
        )
        
        # Assertions
        assert response.status_code == 200
        assert response.json() == {"message": "Password updated successfully"}
        mock_auth_svc.change_password.assert_called_once()
    
    @patch('app.api.routes.auth.auth_service')
    def test_change_password_incorrect_current_password_route(self, mock_auth_svc, auth_test_client):
        """Test para cambiar la contraseña con contraseña actual incorrecta"""
        # Get test client and mocks
        client, mock_user, _ = auth_test_client
        
        # Configure auth service mock to fail authentication
        mock_auth_svc.authenticate.return_value = None
        
        # Create token headers
        token = "test_token"
        token_headers = {"Authorization": f"Bearer {token}"}
        
        # Make request with the /api/v1 prefix
        response = client.post(
            "/api/v1/auth/change-password/", 
            json={
                "current_password": "wrong_password",
                "new_password": "new_secure_password"
            },
            headers=token_headers
        )
        
        # Assertions
        assert response.status_code == 400
        assert "Incorrect current password" in response.json()["detail"]
        mock_auth_svc.change_password.assert_not_called()
