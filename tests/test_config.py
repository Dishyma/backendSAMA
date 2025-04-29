"""
Configuración para pruebas unitarias
"""
from unittest.mock import patch, MagicMock
import pytest
from fastapi import FastAPI, Depends

# Patch para evitar la conexión a la base de datos real
def setup_test_app(app: FastAPI):
    """
    Configura una aplicación FastAPI para pruebas sin conexión a base de datos real
    """
    from app.api.routes import auth, roles, users, location
    
    # Importar la configuración para obtener el prefijo API
    from app.core.config import settings
    api_prefix = settings.API_V1_STR
    
    # Registrar las rutas necesarias para las pruebas
    app.include_router(auth.router, prefix=f"{api_prefix}/auth", tags=["auth"])
    app.include_router(roles.router, prefix=f"{api_prefix}/roles", tags=["roles"])
    app.include_router(users.router, prefix=f"{api_prefix}/users", tags=["users"])
    app.include_router(location.router, prefix=f"{api_prefix}/location", tags=["location"])
    
    return app

# Función para aplicar los patches necesarios para las pruebas
def apply_test_patches():
    """
    Aplica los patches necesarios para evitar conexiones a servicios externos
    """
    patches = []
    
    # Patch para evitar la conexión a la base de datos
    db_patch = patch('app.core.decorators.get_db')
    mock_db = db_patch.start()
    mock_db.return_value = MagicMock()
    patches.append(db_patch)
    
    # Patch para Firebase
    firebase_patch = patch('app.core.firebase.initialize_firebase')
    mock_firebase = firebase_patch.start()
    patches.append(firebase_patch)
    
    # Patch para envío de emails
    email_patch = patch('app.services.email.send_verification_email')
    mock_email = email_patch.start()
    mock_email.return_value = None
    patches.append(email_patch)
    
    return patches

def teardown_patches(patches):
    """
    Detiene todos los patches aplicados
    """
    for p in patches:
        p.stop()
