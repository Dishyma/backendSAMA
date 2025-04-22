"""
Main application module for QuieroAprender API.

This module initializes the FastAPI application, sets up:
- Database tables
- CORS middleware
- API router with versioning
- OpenAPI documentation
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1.api import api_router
from app.models import Base  # Updated import
from app.core.database import engine

# Initialize database tables on application startup
Base.metadata.create_all(bind=engine)

# Create FastAPI application instance with configuration
app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# Set all CORS enabled origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)

# Include versioned API routes
app.include_router(api_router, prefix=settings.API_V1_STR)