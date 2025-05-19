from typing import Dict, Any
from jose import jwt
from datetime import datetime, timedelta
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from pydantic import EmailStr
from app.core.config import settings

email_conf = ConnectionConfig(
    MAIL_USERNAME=settings.SMTP_USER,
    MAIL_PASSWORD=settings.SMTP_PASSWORD,
    MAIL_FROM=settings.EMAILS_FROM_EMAIL,
    MAIL_PORT=settings.SMTP_PORT,
    MAIL_SERVER=settings.SMTP_HOST,
    MAIL_FROM_NAME=settings.EMAILS_FROM_NAME,
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True
)

async def send_email(
    email_to: str,
    subject_template: str,
    html_template: str,
) -> None:
    message = MessageSchema(
        subject=subject_template,
        recipients=[email_to],
        body=html_template,
        subtype="html"
    )
    
    fm = FastMail(email_conf)
    await fm.send_message(message)

def generate_verification_token(email: str) -> str:
    delta = timedelta(hours=settings.EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS)
    now = datetime.utcnow()
    expires = now + delta
    exp = expires.timestamp()
    encoded_jwt = jwt.encode(
        {"exp": exp, "nbf": now.timestamp(), "sub": email},
        settings.SECRET_KEY,
        algorithm="HS256",
    )
    return encoded_jwt

def verify_verification_token(token: str) -> str:
    try:
        decoded_token = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        return decoded_token["sub"]
    except jwt.JWTError:
        return None

def generate_password_reset_token(email: str) -> str:
    delta = timedelta(hours=settings.PASSWORD_RESET_TOKEN_EXPIRE_HOURS)
    now = datetime.utcnow()
    expires = now + delta
    exp = expires.timestamp()
    encoded_jwt = jwt.encode(
        {"exp": exp, "sub": email},
        settings.SECRET_KEY,
        algorithm="HS256",
    )
    return encoded_jwt

def verify_password_reset_token(token: str) -> str:
    try:
        decoded_token = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        return decoded_token.get("sub")
    except (jwt.JWTError, KeyError):
        return None

async def send_verification_email(email_to: str, token: str) -> None:
    verification_url = f"{settings.SERVER_HOST}{settings.API_V1_STR}/verification/verify-email/{token}"
    subject = f"{settings.PROJECT_NAME} - Verify your email"
    html_template = f"""
        <p>Hi,</p>
        <p>Please verify your email by clicking on the following link:</p>
        <p><a href="{verification_url}">{verification_url}</a></p>
        <p>If you didn't request this, you can ignore this email.</p>
    """
    await send_email(email_to=email_to, subject_template=subject, html_template=html_template)

async def send_reset_password_email(email_to: str, token: str) -> None:
    # Usar la URL del frontend en lugar del backend
    reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"
    subject = f"{settings.PROJECT_NAME} - Password recovery"
    html_template = f"""
        <p>Hi,</p>
        <p>To reset your password, click on the following link:</p>
        <p><a href="{reset_url}">{reset_url}</a></p>
        <p>If you didn't request this, you can ignore this email.</p>
        <p>This link will expire in 24 hours.</p>
    """
    await send_email(email_to=email_to, subject_template=subject, html_template=html_template)

async def send_booking_cancellation_email(email_to: str, class_name: str, date: str, time: str, cancelled_by: str) -> None:
    """
    Envía un correo de notificación cuando una reserva ha sido cancelada
    
    Args:
        email_to: Correo del destinatario
        class_name: Nombre de la clase
        date: Fecha de la clase
        time: Hora de la clase
        cancelled_by: Indica quién canceló la reserva ('student' o 'teacher')
    """
    if cancelled_by == "student":
        subject = f"{settings.PROJECT_NAME} - Reserva cancelada por estudiante"
        html_template = f"""
            <p>Hola,</p>
            <p>Te informamos que un estudiante ha cancelado su reserva para la clase:</p>
            <p><strong>{class_name}</strong></p>
            <p>Fecha: {date}</p>
            <p>Hora: {time}</p>
            <p>La disponibilidad ha sido actualizada y el espacio está nuevamente disponible para otros estudiantes.</p>
            <p>Gracias por usar {settings.PROJECT_NAME}.</p>
        """
    else:  # cancelled_by == "teacher"
        subject = f"{settings.PROJECT_NAME} - Clase cancelada por profesor"
        html_template = f"""
            <p>Hola,</p>
            <p>Lamentamos informarte que tu reserva para la siguiente clase ha sido cancelada por el profesor:</p>
            <p><strong>{class_name}</strong></p>
            <p>Fecha: {date}</p>
            <p>Hora: {time}</p>
            <p>Te recomendamos buscar otra clase disponible en nuestra plataforma.</p>
            <p>Gracias por usar {settings.PROJECT_NAME}.</p>
        """
    
    await send_email(email_to=email_to, subject_template=subject, html_template=html_template)

async def send_booking_confirmation_email(email_to: str, class_name: str, date: str, time: str, recipient_type: str, teacher_name: str = None, student_name: str = None) -> None:
    """
    Envía un correo de notificación cuando se ha realizado una nueva reserva
    
    Args:
        email_to: Correo del destinatario
        class_name: Nombre de la clase
        date: Fecha de la clase
        time: Hora de la clase
        recipient_type: Tipo de destinatario ('student' o 'teacher')
        teacher_name: Nombre del profesor (opcional, solo para correos a estudiantes)
        student_name: Nombre del estudiante (opcional, solo para correos a profesores)
    """
    if recipient_type == "student":
        subject = f"{settings.PROJECT_NAME} - Confirmación de reserva de clase"
        html_template = f"""
            <p>Hola,</p>
            <p>Te confirmamos que has reservado correctamente la siguiente clase:</p>
            <p><strong>{class_name}</strong></p>
            <p>Fecha: {date}</p>
            <p>Hora: {time}</p>
            <p>Profesor: {teacher_name or 'No especificado'}</p>
            <p>Recuerda estar a tiempo para tu clase. Si necesitas cancelar, puedes hacerlo desde la plataforma.</p>
            <p>Gracias por usar {settings.PROJECT_NAME}.</p>
        """
    else:  # recipient_type == "teacher"
        subject = f"{settings.PROJECT_NAME} - Nueva reserva para tu clase"
        html_template = f"""
            <p>Hola,</p>
            <p>Te informamos que un estudiante ha reservado una de tus clases:</p>
            <p><strong>{class_name}</strong></p>
            <p>Fecha: {date}</p>
            <p>Hora: {time}</p>
            <p>Estudiante: {student_name or 'No especificado'}</p>
            <p>Puedes ver los detalles completos en la plataforma.</p>
            <p>Gracias por usar {settings.PROJECT_NAME}.</p>
        """
    
    await send_email(email_to=email_to, subject_template=subject, html_template=html_template)
