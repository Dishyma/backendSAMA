"""
Module for patching database connections for tests
"""
import os
from unittest.mock import patch, MagicMock

# Store active patches as module variables
_db_patches = []

def setup_test_db():
    """
    Set up all necessary database patches to prevent real connections
    """
    global _db_patches
    
    # Set PostgreSQL connection string that meets format validation
    # but will never be used because we patch DB connections
    os.environ["DATABASE_URL"] = "postgresql://testuser:testpass@localhost:5432/testdb"
    
    # Create patches for all database-related modules
    _db_patches = [
        patch('sqlalchemy.create_engine'),
        patch('sqlalchemy.orm.sessionmaker'),
        patch('sqlalchemy.orm.Session'),
        patch('sqlalchemy.ext.declarative.declarative_base'),
        patch('app.core.database.SessionLocal'),
        patch('app.core.database.engine'),
    ]
    
    # Start all patches
    for p in _db_patches:
        mock = p.start()
        if "Session" in p.target:
            # For session objects, make them return a properly configured mock session
            mock.return_value = create_mock_session()
    
    # Additional mock configurations for specific targets
    return _db_patches

def create_mock_session():
    """Create a properly configured mock database session"""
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
    
    return mock_session

def teardown_test_db():
    """Stop all active database patches"""
    global _db_patches
    for p in _db_patches:
        p.stop()
    _db_patches = []

# Exported functions that were previously used in tests
def apply_test_patches():
    """Legacy function for backward compatibility"""
    patches_list = setup_test_db()
    return patches_list

def teardown_patches(patches):
    """Legacy function for backward compatibility"""
    if patches and isinstance(patches, list):
        for p in patches:
            if hasattr(p, 'stop'):
                p.stop()
    else:
        # Fall back to using module variable if needed
        teardown_test_db()
