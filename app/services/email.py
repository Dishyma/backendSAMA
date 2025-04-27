from app.core.email_verification import create_email_verification_token
from app.core.email import send_verification_email as core_send_verification_email

async def send_verification_email(email: str) -> None:
    """
    Envía un correo de verificación al usuario
    """
    token = create_email_verification_token(email)
    await core_send_verification_email(email_to=email, token=token)
