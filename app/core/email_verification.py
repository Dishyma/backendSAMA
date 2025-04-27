from datetime import datetime, timedelta
from typing import Optional
from jose import jwt
from app.core.config import settings

def create_email_verification_token(email: str) -> str:
    """
    Crea un token de verificación de correo electrónico
    """
    delta = timedelta(hours=48)  # El token expira en 48 horas
    expire = datetime.utcnow() + delta
    to_encode = {
        "exp": expire,
        "email": email,
        "type": "email_verification"
    }
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def verify_email_token(token: str) -> Optional[str]:
    """
    Verifica el token y retorna el email si es válido
    """
    try:
        decoded_token = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        if decoded_token["type"] != "email_verification":
            return None
        return decoded_token["email"]
    except jwt.JWTError:
        return None
