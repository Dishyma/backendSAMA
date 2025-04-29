"""
Configuración de base de datos para pruebas
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from unittest.mock import Mock, MagicMock

# Crear un motor SQLite en memoria para pruebas
TEST_SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
test_engine = create_engine(TEST_SQLALCHEMY_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

# Función para obtener una sesión de base de datos de prueba
def get_test_db():
    """
    Proporciona una sesión de base de datos para pruebas
    """
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

# Función para obtener un mock de sesión de base de datos
def get_mock_db():
    """
    Proporciona un mock de sesión de base de datos para pruebas
    """
    mock_db = MagicMock(spec=Session)
    yield mock_db
