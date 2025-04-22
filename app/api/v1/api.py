# app/api/v1/api.py
"""
Main API router module for version 1 of the QuieroAprender API.

This module aggregates all endpoint routers into a single API router
and defines the URL prefixes and tags for each endpoint group:

Endpoints:
    - /auth: Authentication and token management
    - /users: User account and profile management
    - /classes: Class creation and management
    - /slots: Time slot availability and scheduling
    - /bookings: Class booking and reservation management

All endpoints are prefixed with /api/v1 when included in the main application.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import auth, users, classes, slots, bookings

# Create main API router for version 1
api_router = APIRouter()

# Include all endpoint routers with their prefixes and tags
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(classes.router, prefix="/classes", tags=["classes"])
api_router.include_router(slots.router, prefix="/slots", tags=["slots"])
api_router.include_router(bookings.router, prefix="/bookings", tags=["bookings"])