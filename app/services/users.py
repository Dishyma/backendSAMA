from typing import Any, Dict, List, Optional, Union
from sqlalchemy.orm import Session
from app.repositories import users as users_repository
from app.schemas.user import UserCreate, UserUpdate
from app.models.user import User, UserRole
from fastapi.encoders import jsonable_encoder
from app.core.security import get_password_hash, verify_password

class UserService:
    @staticmethod
    def get_user(db: Session, user_id: int) -> Optional[User]:
        return users_repository.get_user(db, user_id)
    
    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        return users_repository.get_user_by_email(db, email)
    
    @staticmethod
    def get_users(
        db: Session, 
        skip: int = 0, 
        limit: int = 100,
        role: Optional[UserRole] = None
    ) -> List[User]:
        return users_repository.get_users(db, skip=skip, limit=limit, role=role)
    
    @staticmethod
    async def create_user(db: Session, user_in: UserCreate, force_active: bool = False) -> User:
        # Check if user exists
        user = users_repository.get_user_by_email(db, email=user_in.email)
        if user:
            raise HTTPException(
                status_code=400,
                detail="The user with this email already exists in the system",
            )

        # Crear usuario (inactivo por defecto a menos que force_active sea True)
        user = users_repository.create_user(db=db, user_in=user_in, force_active=force_active)

        # Si no es force_active, enviar correo de verificación
        if not force_active:
            from app.services.email import send_verification_email
            await send_verification_email(user.email)

        return user
    
    @staticmethod
    def update_user(db: Session, *, db_obj: User, obj_in: Union[UserUpdate, Dict[str, Any]]) -> User:
        obj_data = jsonable_encoder(db_obj)
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.dict(exclude_unset=True)
        if update_data.get("password"):
            hashed_password = get_password_hash(update_data["password"])
            del update_data["password"]
            update_data["hashed_password"] = hashed_password
        for field in obj_data:
            if field in update_data:
                setattr(db_obj, field, update_data[field])
        
        # Verificar si el perfil está completo después de la actualización
        UserService.check_profile_completeness(db_obj)
        
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj
        
    @staticmethod
    def check_profile_completeness(user: User) -> bool:
        """
        Verifica si el perfil del usuario está completo y actualiza el campo profile_completed.
        Un perfil se considera completo si tiene todos los campos de ubicación requeridos
        y una imagen de perfil.
        
        Args:
            user: El objeto de usuario a verificar
            
        Returns:
            bool: True si el perfil está completo, False en caso contrario
        """
        # Campos requeridos para considerar un perfil completo
        required_fields = [
            user.country_code,
            user.country_name,
            user.state_code,
            user.state_name,
            user.city_name,
            user.city_id,
            user.address,
            user.profile_picture,  # Ahora la imagen de perfil es un campo requerido
            # Puedes agregar más campos según tus requisitos
        ]
        
        # Verificar si todos los campos requeridos tienen valor
        is_complete = all(field is not None for field in required_fields)
        
        # Actualizar el campo profile_completed si es necesario
        if user.profile_completed != is_complete:
            user.profile_completed = is_complete
            
        return is_complete
    
    @staticmethod
    def delete_user(self, db: Session, *, db_obj: User) -> User:
        return users_repository.delete_user(db, db_obj=db_obj)

    def deactivate_user(self, db: Session, *, db_obj: User) -> User:
        """Desactiva un usuario sin eliminarlo de la base de datos."""
        return users_repository.deactivate_user(db, db_obj=db_obj)

user_service = UserService()