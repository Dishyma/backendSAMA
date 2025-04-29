from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.services.role import role_service
from app.services.users import user_service
from app.core.decorators import get_db, get_current_user, get_current_active_user, get_current_admin_user, all_users, admin_required
from app.models.user import User as UserModel
from app.schemas.user import User, Role

router = APIRouter()

@router.get("/", response_model=List[Role])
def get_all_roles(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> Any:
    """
    Obtiene todos los roles disponibles en el sistema.
    """
    return role_service.get_all_roles(db)

@router.get("/me", response_model=List[Role])
def get_my_roles(
    current_user: UserModel = Depends(get_current_user),
) -> Any:
    """
    Obtiene los roles del usuario autenticado.
    """
    # Convertir los objetos Role a diccionarios compatibles con el schema
    result = []
    for role in current_user.roles:
        # Intentar diferentes métodos de serialización para máxima compatibilidad
        if hasattr(role, 'model_dump') and callable(role.model_dump):
            result.append(role.model_dump())
        elif hasattr(role, 'dict') and callable(role.dict):
            result.append(role.dict())
        else:
            # Fallback manual para objetos que no tienen métodos de serialización
            result.append({
                "id": role.id,
                "name": role.name,
                "description": getattr(role, 'description', None)
            })
    return result

@router.post("/users/{user_id}/roles/{role_name}", response_model=User)
def add_role_to_user(
    user_id: int,
    role_name: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin_user),
) -> Any:
    """
    Agrega un rol a un usuario.
    Solo administradores pueden asignar roles.
    """
    # Usando el decorador get_current_admin_user ya no necesitamos verificar manualmente
    
    # Obtener el usuario al que se le asignará el rol
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="Usuario no encontrado",
        )
    
    try:
        updated_user = role_service.add_role_to_user(db, user, role_name)
        return updated_user
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

@router.delete("/users/{user_id}/roles/{role_name}", response_model=User)
def remove_role_from_user(
    user_id: int,
    role_name: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin_user),
) -> Any:
    """
    Elimina un rol de un usuario.
    Solo administradores pueden quitar roles.
    """
    # Usando el decorador get_current_admin_user ya no necesitamos verificar manualmente
    
    # Obtener el usuario al que se le quitará el rol
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="Usuario no encontrado",
        )
    
    try:
        updated_user = role_service.remove_role_from_user(db, user, role_name)
        return updated_user
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

@router.post("/me/roles/{role_name}", response_model=User)
def add_role_to_me(
    role_name: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> Any:
    """
    Permite a un usuario agregar el rol de profesor o estudiante a sí mismo.
    - Cualquier usuario puede agregarse el rol de estudiante
    - Cualquier usuario puede agregarse el rol de profesor
    - No se permite agregar otros roles (como admin)
    """
    # Verificar si el usuario está activo
    if not current_user.is_active:
        raise HTTPException(
            status_code=400,
            detail="El usuario debe estar activo para modificar sus roles",
        )
        
    # Solo permitir agregar roles de profesor o estudiante
    if role_name not in ["teacher", "student"]:
        raise HTTPException(
            status_code=400,
            detail="Solo puedes agregarte los roles de profesor o estudiante",
        )
    
    try:
        updated_user = role_service.add_role_to_user(db, current_user, role_name)
        return updated_user
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )
