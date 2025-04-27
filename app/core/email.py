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
