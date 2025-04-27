# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import Base, engine, SessionLocal
from app.api.routes import router
from app.services.users import UserService
from app.schemas.user import UserCreate
from app.models.user import UserRole
from app.core.init_db import init_location_data
from app.services.role import role_service
from app.models.role import Role
from app.services.auth import auth_service

# Crear tablas de la base de datos
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Class Scheduler API",
    description="API for scheduling and booking classes between teachers and students",
    version="1.0.0",
)

# Configurar CORS
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Incluir todas las rutas
app.include_router(router)

@app.on_event("startup")
async def startup_event() -> None:
    """
    Inicializa datos necesarios al iniciar la aplicación
    """
    db = SessionLocal()
    try:
        # Inicializar roles en la base de datos
        print("👥 Inicializando roles del sistema...")
        
        # Crear roles predefinidos si no existen
        def init_roles(db: Session):
            """Inicializa los roles predefinidos en la base de datos"""
            predefined_roles = [
                {"name": "admin", "description": "Administrador del sistema"},
                {"name": "teacher", "description": "Profesor que puede crear y gestionar clases"},
                {"name": "student", "description": "Estudiante que puede reservar clases"}
            ]
            
            for role_data in predefined_roles:
                existing_role = db.query(Role).filter(Role.name == role_data["name"]).first()
                if not existing_role:
                    new_role = Role(**role_data)
                    db.add(new_role)
                    print(f"✅ Rol '{role_data['name']}' creado")
            
            db.commit()

        # Inicializar roles
        init_roles(db)
        
        # Inicializar datos de ubicación
        print("🌍 Inicializando datos de países, estados y ciudades...")
        init_location_data(db)
        
        # Crear superusuario si es necesario
        if not all([settings.FIRST_SUPERUSER, settings.FIRST_SUPERUSER_PASSWORD]):
            return

        # Verificar si el superusuario ya existe
        existing_user = auth_service.get_user_by_email(db, settings.FIRST_SUPERUSER)
        
        if existing_user:
            # Asegurarse de que el superusuario tenga el rol de admin
            if not role_service.has_role(existing_user, "admin"):
                role_service.add_role_to_user(db, existing_user, "admin")
                print("✅ Asignado rol de admin al superusuario existente")
            else:
                print("✅ First superuser already exists with admin role")
            return
            
        # Crear el superusuario con el rol de admin
        user_data = UserCreate(
            email=settings.FIRST_SUPERUSER,
            password=settings.FIRST_SUPERUSER_PASSWORD,
            first_name="Admin",
            last_name="User",
            roles=["admin"],  # Asignar rol de admin
            is_active=True
        )
        
        # Usar auth_service.register_user que maneja correctamente la asignación de roles
        created_user = auth_service.register_user(db, user_in=user_data)
        if created_user:
            # Activar el usuario manualmente ya que register_user no tiene opción force_active
            created_user.is_active = True
            db.add(created_user)
            db.commit()
            db.refresh(created_user)
            print(f"✅ Created first superuser: {created_user.email}")
        else:
            print("❌ Error al crear el superusuario")
            
    except Exception as e:
        print(f"❌ Error en la inicialización: {str(e)}")
    finally:
        db.close()

@app.get("/", tags=["Root"])
def read_root():
    """
    Endpoint raíz con información básica
    """
    return {
        "message": "Welcome to the Class Scheduler API",
        "docs": "/docs",
        "version": "1.0.0"
    }