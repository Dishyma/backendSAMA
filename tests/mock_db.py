"""
Configuración para mockear la base de datos en pruebas
"""
from unittest.mock import Mock, MagicMock, patch
import pytest
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Crear un motor SQLite en memoria para pruebas (no se usará realmente)
TEST_SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

# Función para crear un mock de sesión de base de datos
def create_mock_db():
    """
    Crea un mock de sesión de base de datos con todas las funciones necesarias
    """
    mock_db = MagicMock(spec=Session)
    
    # Configurar métodos comunes
    mock_db.commit = MagicMock()
    mock_db.rollback = MagicMock()
    mock_db.close = MagicMock()
    mock_db.add = MagicMock()
    mock_db.delete = MagicMock()
    mock_db.refresh = MagicMock()
    
    # Configurar método query para devolver otro mock
    mock_query = MagicMock()
    mock_filter = MagicMock()
    mock_first = MagicMock(return_value=None)  # Por defecto devuelve None
    
    mock_filter.return_value.first = mock_first
    mock_filter.return_value.all = MagicMock(return_value=[])
    mock_query.filter = mock_filter
    mock_query.all = MagicMock(return_value=[])
    
    mock_db.query = MagicMock(return_value=mock_query)
    
    return mock_db

# Función para aplicar los patches necesarios para evitar conexiones a la base de datos
def apply_db_patches():
    """
    Aplica todos los patches necesarios para evitar conexiones a la base de datos
    """
    patches = []
    
    # Patch para SessionLocal
    session_patch = patch('app.core.database.SessionLocal')
    mock_session = session_patch.start()
    mock_session.return_value = create_mock_db()
    patches.append(session_patch)
    
    # Patch para create_all
    create_all_patch = patch('app.core.database.Base.metadata.create_all')
    create_all_patch.start()
    patches.append(create_all_patch)
    
    # Patch para get_db
    get_db_patch = patch('app.core.decorators.get_db')
    mock_get_db = get_db_patch.start()
    mock_get_db.return_value = create_mock_db()
    patches.append(get_db_patch)
    
    # Patch para engine
    engine_patch = patch('app.core.database.engine')
    engine_patch.start()
    patches.append(engine_patch)
    
    return patches

# Función para detener todos los patches
def stop_db_patches(patches):
    """
    Detiene todos los patches aplicados
    """
    for p in patches:
        p.stop()
