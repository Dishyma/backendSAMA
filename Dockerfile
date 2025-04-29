# Dockerfile
FROM python:3.13-slim
LABEL authors="dishyma"

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /app

# Install pipenv and required system packages
RUN pip install --no-cache-dir pipenv

# Copy Pipfile, Pipfile.lock, .env and Firebase credentials
COPY Pipfile Pipfile.lock .env firebase-credentials.json credenciales-google-calendar.json ./

# Install dependencies
RUN pipenv install --system --deploy

# Copy project
COPY ./app /app/app

# Run the application with environment variables from .env
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]