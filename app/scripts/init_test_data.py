#!/usr/bin/env python
"""
Script para inicializar datos de prueba
"""
import os
import sys
import logging
from datetime import datetime, timedelta

# Añadir el directorio raíz al path para poder importar los módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.class_category import ClassCategory
from app.models.class_type import ClassType
from app.models.class_model import Class
from app.models.class_slot import ClassSlot
from app.models.user import User

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_test_data():
    """
    Inicializar datos de prueba para el desarrollo
    """
    db = SessionLocal()
    try:
        # Verificar si ya hay datos de prueba
        if db.query(Class).count() > 0:
            logger.info("Ya existen datos de prueba en la base de datos. No se crearán nuevos datos.")
            return
        
        # Buscar usuarios con rol de profesor
        teachers = db.query(User).filter(User.roles.any(name="teacher")).all()
        
        if not teachers:
            logger.warning("No se encontraron profesores en la base de datos. No se pueden crear clases de prueba.")
            return
        
        # Crear clases de prueba
        test_classes = [
            {
                "title": "Inglés Conversacional",
                "description": "Aprende inglés con enfoque en conversación para principiantes y nivel intermedio",
                "category": ClassCategory.LANGUAGE,
                "price": 25000,
                "teacher_id": teachers[0].id,
                "location": "Bogotá, Colombia",
                "class_type": ClassType.GROUP,
                "willing_to_travel": True,
                "travel_radius": 10.0,
                "latitude": 4.7110,
                "longitude": -74.0721,
                "is_virtual": False
            },
            {
                "title": "Guitarra para Principiantes",
                "description": "Aprende los fundamentos de la guitarra acústica y eléctrica",
                "category": ClassCategory.MUSIC,
                "price": 30000,
                "teacher_id": teachers[0].id if len(teachers) == 1 else teachers[1].id,
                "location": "Medellín, Colombia",
                "class_type": ClassType.INDIVIDUAL,
                "willing_to_travel": False,
                "travel_radius": None,
                "latitude": 6.2476,
                "longitude": -75.5658,
                "is_virtual": False
            },
            {
                "title": "Matemáticas Avanzadas",
                "description": "Clases de cálculo, álgebra lineal y estadística para universitarios",
                "category": ClassCategory.ACADEMIC,
                "price": 35000,
                "teacher_id": teachers[0].id,
                "location": "Cali, Colombia",
                "class_type": ClassType.INDIVIDUAL,
                "willing_to_travel": True,
                "travel_radius": 5.0,
                "latitude": 3.4516,
                "longitude": -76.5320,
                "is_virtual": False
            },
            {
                "title": "Programación Python - Curso Virtual",
                "description": "Aprende a programar en Python desde cero con clases virtuales interactivas",
                "category": ClassCategory.TECHNOLOGY,
                "price": 40000,
                "teacher_id": teachers[0].id,
                "location": None,
                "class_type": ClassType.VIRTUAL_GROUP,
                "willing_to_travel": False,
                "travel_radius": None,
                "latitude": None,
                "longitude": None,
                "is_virtual": True,
                "virtual_platform": "Zoom",
                "virtual_instructions": "El enlace de Zoom se enviará por correo electrónico 1 hora antes de la clase. Necesitarás tener instalado Python en tu computadora."
            },
            {
                "title": "Tutoría de Física - Virtual",
                "description": "Clases personalizadas de física para estudiantes universitarios",
                "category": ClassCategory.ACADEMIC,
                "price": 45000,
                "teacher_id": teachers[0].id if len(teachers) == 1 else teachers[1].id,
                "location": None,
                "class_type": ClassType.VIRTUAL_INDIVIDUAL,
                "willing_to_travel": False,
                "travel_radius": None,
                "latitude": None,
                "longitude": None,
                "is_virtual": True,
                "virtual_platform": "Google Meet",
                "virtual_instructions": "Se enviará un enlace de Google Meet por correo electrónico antes de la clase. Por favor, ten preparados tus problemas o dudas específicas."
            }
        ]
        
        # Crear las clases
        created_classes = []
        for class_data in test_classes:
            db_class = Class(**class_data)
            db.add(db_class)
            db.flush()  # Para obtener el ID
            created_classes.append(db_class)
        
        # Crear slots para las clases
        now = datetime.utcnow()
        
        for db_class in created_classes:
            # Crear 5 slots para cada clase
            for i in range(5):
                start_time = now + timedelta(days=i+1, hours=10)  # Slots a las 10 AM
                end_time = start_time + timedelta(hours=1)  # Duración de 1 hora
                
                slot = ClassSlot(
                    class_id=db_class.id,
                    start_time=start_time,
                    end_time=end_time,
                    is_available=True
                )
                db.add(slot)
                
                # Crear otro slot por la tarde
                start_time = now + timedelta(days=i+1, hours=15)  # Slots a las 3 PM
                end_time = start_time + timedelta(hours=1)  # Duración de 1 hora
                
                slot = ClassSlot(
                    class_id=db_class.id,
                    start_time=start_time,
                    end_time=end_time,
                    is_available=True
                )
                db.add(slot)
        
        db.commit()
        logger.info(f"Se han creado {len(created_classes)} clases de prueba con sus respectivos slots.")
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error al inicializar datos de prueba: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    logger.info("Iniciando creación de datos de prueba...")
    init_test_data()
    logger.info("Proceso de creación de datos de prueba completado.")
