from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.decorators import get_db
from app.core.email_verification import verify_email_token
from app.services.email import send_verification_email
from app.repositories import users as users_repository

router = APIRouter()

@router.get("/verify-email/{token}")
async def verify_email(token: str, db: Session = Depends(get_db)):
    """
    Verifica el email del usuario usando el token enviado
    """
    email = verify_email_token(token)
    if not email:
        raise HTTPException(
            status_code=400,
            detail="Token de verificación inválido o expirado"
        )
    
    user = users_repository.get_user_by_email(db, email)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="Usuario no encontrado"
        )
    
    if user.is_active:
        return {"message": "El correo ya está verificado"}
    
    # Activar el usuario
    user.is_active = True
    db.commit()
    
    return {"message": "Correo verificado exitosamente"}

@router.post("/resend-verification/{email}")
async def resend_verification(email: str, db: Session = Depends(get_db)):
    """
    Reenvía el correo de verificación
    """
    user = users_repository.get_user_by_email(db, email)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="Usuario no encontrado"
        )
    
    if user.is_active:
        raise HTTPException(
            status_code=400,
            detail="El correo ya está verificado"
        )
    
    await send_verification_email(email)
    return {"message": "Correo de verificación reenviado"}
