from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.role import Role
from app.models.user import User

class RoleService:
    @staticmethod
    def get_role_by_name(db: Session, name: str) -> Optional[Role]:
        """Obtiene un rol por su nombre"""
        return db.query(Role).filter(Role.name == name).first()
    
    @staticmethod
    def get_all_roles(db: Session) -> List[Role]:
        """Obtiene todos los roles disponibles"""
        return db.query(Role).all()
    
    @staticmethod
    def add_role_to_user(db: Session, user: User, role_name: str) -> User:
        """Agrega un rol a un usuario"""
        role = RoleService.get_role_by_name(db, role_name)
        if not role:
            raise ValueError(f"El rol '{role_name}' no existe")
        
        # Verificar si el usuario ya tiene este rol
        if role not in user.roles:
            user.roles.append(role)
            db.add(user)
            db.commit()
            db.refresh(user)
        
        return user
    
    @staticmethod
    def remove_role_from_user(db: Session, user: User, role_name: str) -> User:
        """Elimina un rol de un usuario"""
        role = RoleService.get_role_by_name(db, role_name)
        if not role:
            raise ValueError(f"El rol '{role_name}' no existe")
        
        # Verificar si el usuario tiene este rol
        if role in user.roles:
            user.roles.remove(role)
            db.add(user)
            db.commit()
            db.refresh(user)
        
        return user
    
    @staticmethod
    def has_role(user: User, role_name: str) -> bool:
        """Verifica si un usuario tiene un rol específico"""
        return any(role.name == role_name for role in user.roles)
    
    @staticmethod
    def has_any_role(user: User, role_names: List[str]) -> bool:
        """Verifica si un usuario tiene al menos uno de los roles especificados"""
        return any(role.name in role_names for role in user.roles)

role_service = RoleService()
