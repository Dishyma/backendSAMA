import pytest
from unittest.mock import Mock, patch

def test_simple():
    """Un test simple para verificar que pytest funciona correctamente"""
    assert True

# Use the fixture directly instead of usefixtures
@pytest.fixture(autouse=True)
def setup_test_patches(monkeypatch):
    """Set up test patches for the test module"""
    # This is a safer way to handle patches for testing
    yield
    # Cleanup happens automatically

def test_with_patches():
    """Un test que usa los patches configurados"""
    assert True
