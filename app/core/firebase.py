import os
import json
from datetime import datetime
import firebase_admin
from firebase_admin import credentials, storage
from fastapi import UploadFile
import uuid

# Inicializar Firebase
def initialize_firebase():
    """
    Inicializa la conexión con Firebase si no está ya inicializada.
    Busca las credenciales en las variables de entorno o en un archivo local.
    """
    try:
        # Verificar si Firebase ya está inicializado
        firebase_admin.get_app()
    except ValueError:
        # Si no está inicializado, inicializarlo
        try:
            # Intentar obtener credenciales desde variables de entorno
            if os.environ.get('FIREBASE_CREDENTIALS'):
                cred_dict = json.loads(os.environ.get('FIREBASE_CREDENTIALS'))
                cred = credentials.Certificate(cred_dict)
            else:
                # Si no hay variables de entorno, buscar archivo de credenciales
                cred_path = os.environ.get('FIREBASE_CREDENTIALS_PATH', 'firebase-credentials.json')
                cred = credentials.Certificate(cred_path)
            
            # Inicializar la aplicación
            firebase_admin.initialize_app(cred, {
                'storageBucket': os.environ.get('FIREBASE_STORAGE_BUCKET')
            })
            print("Firebase inicializado correctamente")
        except Exception as e:
            print(f"Error al inicializar Firebase: {e}")
            raise

# Función para subir archivos a Firebase Storage
async def upload_file_to_firebase(file: UploadFile, folder: str = "profile_pictures") -> str:
    """
    Sube un archivo a Firebase Storage y devuelve la URL pública.
    
    Args:
        file: El archivo a subir
        folder: La carpeta donde se guardará el archivo en Firebase
        
    Returns:
        str: La URL pública del archivo
    """
    try:
        initialize_firebase()
        
        # Generar un nombre único para el archivo
        file_extension = os.path.splitext(file.filename)[1] if file.filename else ""
        unique_filename = f"{folder}/{uuid.uuid4()}{file_extension}"
        
        # Obtener el bucket
        bucket = storage.bucket()
        
        # Crear un blob y subir el archivo
        blob = bucket.blob(unique_filename)
        
        # Leer el contenido del archivo
        contents = await file.read()
        
        # Subir el archivo
        blob.upload_from_string(
            contents,
            content_type=file.content_type
        )
        
        # Hacer el archivo públicamente accesible
        blob.make_public()
        
        # Devolver la URL pública
        return blob.public_url
    
    except Exception as e:
        print(f"Error al subir archivo a Firebase: {e}")
        raise Exception(f"Error al subir archivo: {str(e)}")
