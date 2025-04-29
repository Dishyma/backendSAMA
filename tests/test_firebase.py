import pytest
from unittest.mock import Mock, patch, AsyncMock, MagicMock
import os
import json
import uuid
from fastapi import UploadFile

from app.core.firebase import initialize_firebase, upload_file_to_firebase

class TestFirebase:
    """Tests para las funcionalidades de Firebase"""
    
    @patch('app.core.firebase.firebase_admin')
    @patch('app.core.firebase.credentials')
    @patch('app.core.firebase.os')
    def test_initialize_firebase_already_initialized(self, mock_os, mock_credentials, mock_firebase_admin):
        """Test para inicializar Firebase cuando ya está inicializado"""
        # Configurar los mocks
        mock_firebase_admin.get_app.return_value = "app"  # Simular que Firebase ya está inicializado
        
        # Ejecutar la función a probar
        initialize_firebase()
        
        # Verificar el resultado
        mock_firebase_admin.get_app.assert_called_once()
        mock_firebase_admin.initialize_app.assert_not_called()
    
    @patch('app.core.firebase.firebase_admin')
    @patch('app.core.firebase.credentials')
    @patch('app.core.firebase.os')
    def test_initialize_firebase_with_env_vars(self, mock_os, mock_credentials, mock_firebase_admin):
        """Test para inicializar Firebase con variables de entorno"""
        # Configurar los mocks
        mock_firebase_admin.get_app.side_effect = ValueError()  # Simular que Firebase no está inicializado
        mock_os.environ.get.side_effect = lambda key, default=None: {
            'FIREBASE_CREDENTIALS': json.dumps({"key": "value"}),
            'FIREBASE_STORAGE_BUCKET': 'test-bucket'
        }.get(key, default)
        
        # Ejecutar la función a probar
        initialize_firebase()
        
        # Verificar el resultado
        mock_firebase_admin.get_app.assert_called_once()
        mock_credentials.Certificate.assert_called_once_with({"key": "value"})
        mock_firebase_admin.initialize_app.assert_called_once()
    
    @patch('app.core.firebase.firebase_admin')
    @patch('app.core.firebase.credentials')
    @patch('app.core.firebase.os')
    def test_initialize_firebase_with_file(self, mock_os, mock_credentials, mock_firebase_admin):
        """Test para inicializar Firebase con archivo de credenciales"""
        # Configurar los mocks
        mock_firebase_admin.get_app.side_effect = ValueError()  # Simular que Firebase no está inicializado
        mock_os.environ.get.side_effect = lambda key, default=None: {
            'FIREBASE_CREDENTIALS': None,
            'FIREBASE_CREDENTIALS_PATH': 'firebase-credentials.json',
            'FIREBASE_STORAGE_BUCKET': 'test-bucket'
        }.get(key, default)
        
        # Ejecutar la función a probar
        initialize_firebase()
        
        # Verificar el resultado
        mock_firebase_admin.get_app.assert_called_once()
        mock_credentials.Certificate.assert_called_once_with('firebase-credentials.json')
        mock_firebase_admin.initialize_app.assert_called_once()
    
    @patch('app.core.firebase.firebase_admin')
    @patch('app.core.firebase.storage')
    @patch('app.core.firebase.uuid')
    @patch('app.core.firebase.os')
    @patch('app.core.firebase.initialize_firebase')
    async def test_upload_file_to_firebase(self, mock_initialize, mock_os, mock_uuid, mock_storage, mock_firebase_admin):
        """Test para subir un archivo a Firebase Storage"""
        # Configurar los mocks
        mock_uuid.uuid4.return_value = "test-uuid"
        mock_os.path.splitext.return_value = ("filename", ".jpg")
        
        # Mock para el bucket y blob
        mock_bucket = Mock()
        mock_blob = Mock()
        mock_storage.bucket.return_value = mock_bucket
        mock_bucket.blob.return_value = mock_blob
        mock_blob.public_url = "https://storage.googleapis.com/test-bucket/profile_pictures/test-uuid.jpg"
        
        # Mock para el archivo a subir
        mock_file = AsyncMock(spec=UploadFile)
        mock_file.filename = "test.jpg"
        mock_file.content_type = "image/jpeg"
        mock_file.read = AsyncMock(return_value=b"file_content")
        
        # Ejecutar la función a probar
        result = await upload_file_to_firebase(mock_file)
        
        # Verificar el resultado
        assert result == "https://storage.googleapis.com/test-bucket/profile_pictures/test-uuid.jpg"
        mock_initialize.assert_called_once()
        mock_storage.bucket.assert_called_once()
        mock_bucket.blob.assert_called_once_with("profile_pictures/test-uuid.jpg")
        mock_file.read.assert_called_once()
        mock_blob.upload_from_string.assert_called_once_with(b"file_content", content_type="image/jpeg")
        mock_blob.make_public.assert_called_once()
    
    @patch('app.core.firebase.initialize_firebase')
    async def test_upload_file_to_firebase_error(self, mock_initialize):
        """Test para manejar errores al subir un archivo a Firebase Storage"""
        # Configurar los mocks
        mock_initialize.side_effect = Exception("Test error")
        
        # Mock para el archivo a subir
        mock_file = AsyncMock(spec=UploadFile)
        mock_file.filename = "test.jpg"
        
        # Ejecutar la función a probar y verificar que lanza la excepción
        with pytest.raises(Exception) as excinfo:
            await upload_file_to_firebase(mock_file)
        
        # Verificar el resultado
        assert "Error al subir archivo" in str(excinfo.value)
        mock_initialize.assert_called_once()


# Remove the problematic patches fixture
@patch('app.api.routes.users.upload_file_to_firebase')
@patch('app.api.routes.users.get_current_user')
class TestProfilePictureUpload:
    """Tests para la funcionalidad de subida de imágenes de perfil"""
    
    async def test_upload_profile_picture(self, mock_get_current_user, mock_upload, client, mock_user, token_headers, db_session):
        """Test para subir una imagen de perfil"""
        # Configurar los mocks
        mock_get_current_user.return_value = mock_user
        mock_upload.return_value = "https://storage.googleapis.com/test-bucket/profile_pictures/test-uuid.jpg"
        
        # Mock para el servicio de usuarios
        with patch('app.api.routes.users.user_service') as mock_user_service:
            mock_user_service.update_profile_picture.return_value = mock_user
            
            # Crear un archivo de prueba
            test_file = b"test file content"
            
            # Hacer la solicitud
            response = client.post(
                "/users/me/upload-profile-picture",
                files={"file": ("test.jpg", test_file, "image/jpeg")},
                headers=token_headers
            )
            
            # Verificar el resultado
            assert response.status_code == 200
            mock_upload.assert_called_once()
            mock_user_service.update_profile_picture.assert_called_once_with(
                mock_user_service.update_profile_picture.call_args[0][0],
                mock_user.id,
                "https://storage.googleapis.com/test-bucket/profile_pictures/test-uuid.jpg"
            )
    
    async def test_upload_profile_picture_error(self, mock_get_current_user, mock_upload, client, mock_user, token_headers):
        """Test para manejar errores al subir una imagen de perfil"""
        # Configurar los mocks
        mock_get_current_user.return_value = mock_user
        mock_upload.side_effect = Exception("Error al subir archivo")
        
        # Crear un archivo de prueba
        test_file = b"test file content"
        
        # Hacer la solicitud
        response = client.post(
            "/users/me/upload-profile-picture",
            files={"file": ("test.jpg", test_file, "image/jpeg")},
            headers=token_headers
        )
        
        # Verificar el resultado
        assert response.status_code == 500
        assert "Error al subir la imagen" in response.json()["detail"]
        mock_upload.assert_called_once()
