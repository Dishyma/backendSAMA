"""
Module for patching database connections and dependencies for testing
"""
from unittest.mock import MagicMock, patch

# Dict to store active patches
_active_patches = {}

def start_db_patching():
    """
    Patch all database-related modules to prevent real connections
    """
    # Patch the core database modules
    patches = {}
    patches['engine'] = patch('app.core.database.create_engine')
    patches['session'] = patch('app.core.database.sessionmaker')
    patches['base'] = patch('app.core.database.Base.metadata.create_all')
    
    # Start all patches
    for name, patcher in patches.items():
        _active_patches[name] = patcher.start()
    
    # Configure mock behaviors
    _active_patches['engine'].return_value = MagicMock()
    _active_patches['session'].return_value = lambda: MagicMock()
    _active_patches['base'].return_value = None
    
    return _active_patches

def stop_db_patching():
    """
    Stop all active database patches
    """
    for name, patcher in _active_patches.items():
        patcher.stop()
    _active_patches.clear()
