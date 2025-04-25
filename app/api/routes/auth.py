from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Body
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import EmailStr

from app.core.decorators import get_db, get_current_user
from app.schemas.token import Token
from app.schemas.user import User, UserCreate
from app.services.auth import auth_service
from app.models.user import User as UserModel
from app.core.email import (
    generate_password_reset_token,
    verify_password_reset_token,
    send_reset_password_email,
)
from app.services.email import send_verification_email

router = APIRouter()

@router.post("/login", response_model=Token)
def login_access_token(
    db: Session = Depends(get_db), form_data: OAuth2PasswordRequestForm = Depends()
) -> Any:
    """
    OAuth2 compatible token login, get an access token for future requests
    """
    user = auth_service.authenticate(
        db, email=form_data.username, password=form_data.password
    )
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    elif not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    
    access_token = auth_service.create_access_token(user_id=user.id)
    return {
        "access_token": access_token,
        "token_type": "bearer",
    }

@router.post("/register", response_model=User, status_code=201)
async def register_new_user(
    *,
    db: Session = Depends(get_db),
    user_in: UserCreate,
) -> Any:
    """
    Create new user without the need to be logged in.
    """
    user = auth_service.register_user(db, user_in=user_in)
    if not user:
        raise HTTPException(
            status_code=400,
            detail="A user with this email already exists.",
        )
    
    # Send verification email
    await send_verification_email(user.email)
    
    return user

@router.post("/forgot-password/{email}")
async def forgot_password(
    email: str,
    db: Session = Depends(get_db),
) -> Any:
    """
    Inicia el proceso de recuperación de contraseña olvidada.
    Envía un correo electrónico con un enlace al frontend para restablecer la contraseña.
    """
    user = auth_service.get_user_by_email(db, email)

    if not user:
        # Return success even if user not found to prevent email enumeration
        return {"message": "Password recovery email sent"}
        
    token = generate_password_reset_token(email)
    await send_reset_password_email(email_to=user.email, token=token)

    return {"message": "Password recovery email sent"}

@router.post("/reset-password/")
async def reset_password(
    token: str = Body(...),
    new_password: str = Body(...),
    db: Session = Depends(get_db),
) -> Any:
    """
    Restablece la contraseña utilizando el token recibido por correo electrónico.
    Este endpoint es llamado desde el frontend después de que el usuario haya hecho clic en el enlace
    de recuperación de contraseña y haya ingresado una nueva contraseña.
    """
    email = verify_password_reset_token(token)
    if not email:
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired token",
        )
    user = auth_service.get_user_by_email(db, email)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )
    
    auth_service.change_password(db, user=user, new_password=new_password)
    return {"message": "Password updated successfully"}

@router.post("/change-password/")
async def change_password(
    current_password: str = Body(...),
    new_password: str = Body(...),
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> Any:
    """
    Change password for authenticated user
    """
    # Verificar que la contraseña actual sea correcta
    user = auth_service.authenticate(db, email=current_user.email, password=current_password)
    if not user:
        raise HTTPException(
            status_code=400,
            detail="Incorrect current password",
        )
    
    # Cambiar la contraseña
    auth_service.change_password(db, user=user, new_password=new_password)
    return {"message": "Password updated successfully"}