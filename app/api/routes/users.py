from typing import Any, List, Union
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.core.decorators import get_db, get_current_user, get_current_active_user, get_current_admin_user, get_current_admin_or_teacher_user, check_user_permission
from app.services.users import user_service
from app.schemas.user import User, UserCreate, UserUpdate, UserPublicInfo
from app.models.user import UserRole
from app.core.firebase import upload_file_to_firebase

router = APIRouter()

@router.get("/me", response_model=User)
def read_user_me(
    current_user: User = Depends(get_current_user),
) -> Any:
    """Get current user."""
    # Verificar que el usuario esté activo
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

@router.get("/me/profile-status")
def check_profile_status(
    current_user: User = Depends(get_current_user),
) -> Any:
    """Verifica si el perfil del usuario está completo.
    Solo el usuario activo puede verificar el estado de su propio perfil.
    """
        
    # Asegurarse de que el estado de completitud esté actualizado
    is_complete = user_service.check_profile_completeness(current_user)
    
    return {
        "profile_completed": is_complete,
        "missing_fields": [
            field for field in [
                "country_code",
                "country_name",
                "state_code",
                "state_name",
                "city_name",
                "city_id",
                "address",
                "profile_picture"
            ] if getattr(current_user, field) is None
        ]
    }

@router.put("/me", response_model=User)
def update_user_me(
    *,
    db: Session = Depends(get_db),
    user_in: UserUpdate,
    current_user: User = Depends(get_current_user),
) -> Any:
    """Actualiza el perfil del usuario actual.
    Solo el usuario activo puede actualizar su propio perfil.
    """
        
    user = user_service.update_user(db, db_obj=current_user, obj_in=user_in)
    return user

@router.post("/me/upload-profile-picture", response_model=User)
async def upload_profile_picture(
    *,
    db: Session = Depends(get_db),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Sube una imagen de perfil para el usuario actual.
    La imagen se almacena en Firebase Storage y la URL se guarda en la base de datos.
    """
    
    # Verificar que el archivo sea una imagen
    if not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="El archivo debe ser una imagen (JPEG, PNG, etc.)"
        )
    
    try:
        # Subir la imagen a Firebase Storage
        profile_picture_url = await upload_file_to_firebase(
            file, 
            folder=f"profile_pictures/{current_user.id}"
        )
        
        # Actualizar la URL de la imagen de perfil en la base de datos
        user = user_service.update_user(
            db, 
            db_obj=current_user, 
            obj_in={"profile_picture": profile_picture_url}
        )
        
        return user
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al subir la imagen: {str(e)}"
        )

@router.get("", response_model=List[UserPublicInfo])
def read_users(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_admin_user),
) -> Any:
    """Retrieve users."""
    users = user_service.get_users(db, skip=skip, limit=limit)
    return users

@router.get("/students", response_model=List[UserPublicInfo])
def read_students(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_admin_or_teacher_user),
) -> Any:
    """Retrieve students. Only accessible by teachers and admins."""
    users = user_service.get_users(db, skip=skip, limit=limit, role=UserRole.STUDENT)
    return users

@router.post("", response_model=User)
def create_user(
    *,
    db: Session = Depends(get_db),
    user_in: UserCreate,
    current_user: User = Depends(get_current_admin_user)
) -> Any:
    """Create new user. Only for admins."""
    user = user_service.get_user_by_email(db, email=user_in.email)
    if user:
        raise HTTPException(
            status_code=400,
            detail="A user with this email already exists.",
        )
    user = user_service.create_user(db, user_in)
    return user

@router.get("/{user_id}", response_model=Union[User, UserPublicInfo])
@check_user_permission()
def read_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Obtiene un usuario por ID.
    - Los administradores pueden ver cualquier usuario con todos sus datos
    - Los profesores pueden ver a sus estudiantes y a sí mismos
    - Los usuarios normales solo pueden verse a sí mismos con datos completos
    - Para otros usuarios, solo se muestra información pública
    """
    # Si el usuario está tratando de ver su propio perfil, redirigir a /me
    if str(current_user.id) == str(user_id):
        return current_user
        
    user = user_service.get_user(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="Usuario no encontrado",
        )
    
    # Determinar si el usuario actual tiene permiso para ver todos los datos
    from app.core.security import has_role
    has_admin_role = has_role(current_user, "admin")
    
    # Si no es administrador, devolver solo información pública
    if not has_admin_role:
        return UserPublicInfo.from_orm(user)
    
    return user

@router.put("/{user_id}", response_model=User)
def update_user(
    *,
    db: Session = Depends(get_db),
    user_id: int,
    user_in: UserUpdate,
    current_user: User = Depends(get_current_admin_user),
) -> Any:
    """Actualiza un usuario. Solo para administradores.
    Los usuarios normales deben usar el endpoint /me para actualizar su propio perfil.
    """
    # Si el administrador está tratando de actualizar su propio perfil, redirigir a /me
    if str(current_user.id) == str(user_id):
        return update_user_me(db=db, user_in=user_in, current_user=current_user)
        
    user = user_service.get_user(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="Usuario no encontrado",
        )
    user = user_service.update_user(db, db_obj=user, obj_in=user_in)
    return user

@router.delete("/{user_id}", response_model=User)
def delete_user(
    *,
    db: Session = Depends(get_db),
    user_id: int,
    current_user: User = Depends(get_current_admin_user),
) -> Any:
    """Delete user. Only for admins."""
    user = user_service.get_user(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )
    user = user_service.delete_user(db, db_obj=user)
    return user

@router.post("/me/deactivate", response_model=User)
def deactivate_me(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Desactiva la cuenta del usuario actual.
    Los administradores no pueden desactivar su propia cuenta.
    """
        
    # Si es admin, no permitir desactivar su cuenta
    if UserRole.ADMIN in current_user.roles:
        raise HTTPException(
            status_code=400,
            detail="Los administradores no pueden desactivar su propia cuenta",
        )
    
    user = user_service.deactivate_user(db, db_obj=current_user)
    return user

@router.post("/{user_id}/deactivate", response_model=User)
def deactivate_user(
    *,
    db: Session = Depends(get_db),
    user_id: int,
    current_user: User = Depends(get_current_admin_user),
) -> Any:
    """Desactiva la cuenta de un usuario. Solo para administradores.
    Los usuarios normales deben usar el endpoint /me/deactivate para desactivar su propia cuenta.
    """
    # Si el administrador está tratando de desactivar su propia cuenta
    if str(current_user.id) == str(user_id):
        raise HTTPException(
            status_code=400,
            detail="Los administradores no pueden desactivar su propia cuenta. Usa otro administrador para hacerlo.",
        )
        
    user = user_service.get_user(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="Usuario no encontrado",
        )
    
    user = user_service.deactivate_user(db, db_obj=user)
    return user