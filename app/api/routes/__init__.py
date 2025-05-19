from fastapi import APIRouter
from app.core.config import settings

# Crear el router principal
router = APIRouter()

# Importar los routers individuales
from app.api.routes.auth import router as auth_router
from app.api.routes.users import router as users_router
from app.api.routes.verification import router as verification_router
from app.api.routes.location import router as location_router
from app.api.routes.roles import router as roles_router
from app.api.routes.classes import router as classes_router
from app.api.routes.bookings import router as bookings_router
from app.api.routes.reviews import router as reviews_router
from app.api.routes.chat import router as chat_router

# Incluir los routers
router.include_router(auth_router, prefix=f"{settings.API_V1_STR}/auth", tags=["Authentication"])
router.include_router(users_router, prefix=f"{settings.API_V1_STR}/users", tags=["Users"])
router.include_router(verification_router, prefix=f"{settings.API_V1_STR}/verification", tags=["Verification"])
router.include_router(location_router, prefix=f"{settings.API_V1_STR}/location", tags=["Location"])
router.include_router(roles_router, prefix=f"{settings.API_V1_STR}/roles", tags=["Roles"])
router.include_router(classes_router, prefix=f"{settings.API_V1_STR}/classes", tags=["Classes"])
router.include_router(bookings_router, prefix=f"{settings.API_V1_STR}/bookings", tags=["Bookings"])
router.include_router(reviews_router, prefix=f"{settings.API_V1_STR}/reviews", tags=["Reviews"])
router.include_router(chat_router, prefix=f"{settings.API_V1_STR}/chat", tags=["Chat"])