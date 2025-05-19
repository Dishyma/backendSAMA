from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.deps import get_current_user
from app.services.review_service import ReviewService
from app.schemas.review_schema import ReviewCreate, ReviewUpdate, ReviewResponse, ReviewsByClass
from app.schemas.user import User

router = APIRouter(
    prefix="",
    tags=["reviews"],
)

review_service = ReviewService()

@router.post("/", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
def create_review(
    review: ReviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Crea una nueva review para una clase.
    
    Este endpoint permite a los estudiantes dejar una valoración (rating) y comentario
    sobre una clase que han tomado. Cada usuario solo puede crear una review por clase.
    
    Parameters:
    - review: Datos de la review (class_id, rating, comment)
    - db: Sesión de base de datos
    - current_user: Usuario autenticado que crea la review
    
    Returns:
    - La review creada con información del usuario y la clase
    
    Raises:
    - 400 Bad Request: Si el usuario ya ha dejado una review para esta clase
    - 404 Not Found: Si la clase no existe
    
    Ejemplo de uso:
    - Crear review: {"class_id": 1, "rating": 4.5, "comment": "Excelente clase!"}
    """
    return review_service.create_review(db, review, current_user.id)


@router.get("/{review_id}", response_model=ReviewResponse)
def get_review(
    review_id: int,
    db: Session = Depends(get_db)
):
    """
    Obtiene una review específica por su ID.
    
    Este endpoint permite consultar los detalles completos de una valoración específica,
    incluyendo la información del usuario que la creó, la clase valorada y la calificación.
    
    Parameters:
    - review_id: Identificador único de la review
    - db: Sesión de base de datos
    
    Returns:
    - Información detallada de la review solicitada
    
    Raises:
    - 404 Not Found: Si la review no existe
    """
    return review_service.get_review_by_id(db, review_id)


@router.get("/class/{class_id}", response_model=ReviewsByClass)
def get_reviews_by_class(
    class_id: int,
    db: Session = Depends(get_db)
):
    """
    Obtiene todas las reviews para una clase específica.
    
    Este endpoint retorna un resumen de las valoraciones de una clase, incluyendo
    todas las reviews individuales, el promedio de calificaciones y el número total
    de valoraciones. Esta información es útil para que los estudiantes puedan evaluar
    la calidad de una clase antes de reservarla.
    
    Parameters:
    - class_id: Identificador único de la clase
    - db: Sesión de base de datos
    
    Returns:
    - Objeto con las estadísticas de la clase (promedio, total) y la lista completa de reviews
    
    Raises:
    - 404 Not Found: Si la clase no existe
    """
    return review_service.get_reviews_by_class_id(db, class_id)


@router.get("/user/{user_id}", response_model=List[ReviewResponse])
def get_reviews_by_user(
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Obtiene todas las reviews hechas por un usuario específico.
    
    Este endpoint permite consultar todas las valoraciones realizadas por un usuario en
    particular, lo que puede ser útil para ver su historial de opiniones y nivel de
    actividad en la plataforma.
    
    Parameters:
    - user_id: Identificador único del usuario
    - db: Sesión de base de datos
    
    Returns:
    - Lista de todas las reviews creadas por el usuario especificado
    
    Raises:
    - 404 Not Found: Si el usuario no existe
    """
    return review_service.get_reviews_by_user_id(db, user_id)


@router.get("/my-reviews", response_model=List[ReviewResponse])
def get_my_reviews(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtiene todas las reviews hechas por el usuario actual autenticado.
    
    Este endpoint permite a un usuario ver todas las valoraciones que ha realizado
    en la plataforma. Es útil para que el usuario pueda consultar y gestionar sus
    propias opiniones sobre clases anteriores.
    
    Parameters:
    - db: Sesión de base de datos
    - current_user: Usuario autenticado actual
    
    Returns:
    - Lista de todas las reviews creadas por el usuario autenticado
    
    Auth:
    - Requiere autenticación: Sí
    """
    return review_service.get_reviews_by_user_id(db, current_user.id)


@router.put("/{review_id}", response_model=ReviewResponse)
def update_review(
    review_id: int,
    review_update: ReviewUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Actualiza una review existente.
    
    Este endpoint permite a un usuario modificar una valoración que haya creado previamente,
    pudiendo cambiar la calificación o el comentario. Por razones de seguridad e integridad,
    solo el autor original de la review puede actualizarla.
    
    Parameters:
    - review_id: Identificador único de la review a actualizar
    - review_update: Datos a actualizar (rating y/o comment)
    - db: Sesión de base de datos
    - current_user: Usuario autenticado actual
    
    Returns:
    - La review actualizada con la información modificada
    
    Raises:
    - 403 Forbidden: Si el usuario no es el autor de la review
    - 404 Not Found: Si la review no existe
    
    Ejemplo de uso:
    - Actualizar rating: {"rating": 5.0}
    - Actualizar comentario: {"comment": "Actualizado: Excelente clase, aprendí mucho!"}
    - Actualizar ambos: {"rating": 5.0, "comment": "Muy recomendable"}
    
    Auth:
    - Requiere autenticación: Sí
    """
    return review_service.update_review(db, review_id, review_update, current_user.id)


@router.delete("/{review_id}", status_code=200)
def delete_review(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Elimina una review existente.
    
    Este endpoint permite a un usuario eliminar completamente una valoración que haya
    creado previamente. Por razones de seguridad e integridad, solo el autor original de
    la review puede eliminarla. Esta operación es irreversible.
    
    Parameters:
    - review_id: Identificador único de la review a eliminar
    - db: Sesión de base de datos
    - current_user: Usuario autenticado actual
    
    Returns:
    - Mensaje de confirmación de la eliminación
    
    Raises:
    - 403 Forbidden: Si el usuario no es el autor de la review
    - 404 Not Found: Si la review no existe
    
    Auth:
    - Requiere autenticación: Sí
    """
    return review_service.delete_review(db, review_id, current_user.id)
