# app/models/base.py
"""
Base model module for SQLAlchemy models.

This module provides the base declarative model and a BaseModel class
that includes common fields used across all database models in the application.
"""

from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, DateTime
from datetime import datetime

# Create the declarative base that all models will inherit from
Base = declarative_base()

class BaseModel(Base):
    """
    Base model class that provides common fields for all database models.
    
    This abstract base class should be inherited by all other model classes
    to ensure consistent handling of primary keys and timestamps.

    Attributes:
        id (int): Primary key for the model, auto-incrementing
        created_at (datetime): Timestamp for when the record was created
        updated_at (datetime): Timestamp for when the record was last updated
    """
    __abstract__ = True

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.now)  # Fixed: removed parentheses to use function reference
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)  # Fixed: removed parentheses