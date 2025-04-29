"""
Test module for changing passwords and authentication routes
"""
import pytest
import uuid
from unittest.mock import Mock, patch, MagicMock
from typing import Any
from fastapi import HTTPException
from fastapi.testclient import TestClient 

from app.models.user import User
from app.api import deps

# This test setup follows the same pattern as test_roles.py which works properly
@patch('app.api.routes.auth.get_current_user')    
@patch('app.api.routes.auth.auth_service')
class TestPasswordAuthRoutes:
    """Tests para las rutas de autenticación relacionadas con cambio de contraseña"""
    
    def test_change_password_route(self, mock_auth_svc, mock_get_current_user, client, mock_user, token_headers):
        """Test para cambiar la contraseña exitosamente"""
        # Configure the mocks
        mock_get_current_user.return_value = mock_user
        mock_auth_svc.authenticate.return_value = mock_user  # Authentication succeeds
        mock_auth_svc.change_password.return_value = mock_user
        
        # Make the request using the correct path WITH api/v1 prefix
        response = client.post("/api/v1/auth/change-password/", json={
            "current_password": "password123",
            "new_password": "new_secure_password"
        }, headers=token_headers)
        
        # Check response
        assert response.status_code == 200
        assert response.json() == {"message": "Password updated successfully"}
        mock_auth_svc.change_password.assert_called_once()
    
    def test_change_password_incorrect_current_password_route(self, mock_auth_svc, mock_get_current_user, client, mock_user, token_headers):
        """Test para cambiar la contraseña con contraseña actual incorrecta"""
        # Configure the mocks
        mock_get_current_user.return_value = mock_user
        mock_auth_svc.authenticate.return_value = None  # Authentication fails
        
        # Make the request using the correct path WITH api/v1 prefix
        response = client.post("/api/v1/auth/change-password/", json={
            "current_password": "wrong_password",
            "new_password": "new_secure_password"
        }, headers=token_headers)
        
        # Check response
        assert response.status_code == 400
        assert "Incorrect current password" in response.json()["detail"]
        mock_auth_svc.change_password.assert_not_called()
