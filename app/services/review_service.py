from typing import List, Optional, Dict, Any
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.review import Review
from app.repositories.review_repository import ReviewRepository
from app.repositories.class_repository import ClassRepository
from app.repositories import users as users_repository
from app.schemas.review_schema import ReviewCreate, ReviewUpdate, ReviewResponse, ReviewsByClass


class ReviewService:
    def __init__(self, 
                 review_repository: ReviewRepository = ReviewRepository(),
                 class_repository: ClassRepository = ClassRepository()):
        self.review_repository = review_repository
        self.class_repository = class_repository

    def create_review(self, db: Session, review: ReviewCreate, user_id: int) -> Review:
        """Crea una nueva review para una clase"""
        # Verificar si la clase existe
        class_obj = self.class_repository.get_class(db, review.class_id)
        if not class_obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"La clase con ID {review.class_id} no existe"
            )
        
        # Verificar si el usuario existe
        user = users_repository.get_user(db, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"El usuario con ID {user_id} no existe"
            )
        
        # Verificar si el usuario puede crear una review (si no ha creado una ya)
        if not self.review_repository.check_if_user_can_review(db, user_id, review.class_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ya has dejado una review para esta clase"
            )
        
        # Crear la review
        return self.review_repository.create_review(db, review, user_id)
    
    def get_review_by_id(self, db: Session, review_id: int) -> Review:
        """Obtiene una review por su ID"""
        review = self.review_repository.get_review_by_id(db, review_id)
        if not review:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"La review con ID {review_id} no existe"
            )
        return review
    
    def get_reviews_by_class_id(self, db: Session, class_id: int) -> ReviewsByClass:
        """Obtiene todas las reviews para una clase específica con estadísticas"""
        # Verificar si la clase existe
        class_obj = self.class_repository.get_class(db, class_id)
        if not class_obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"La clase con ID {class_id} no existe"
            )
        
        # Obtener todas las reviews para la clase
        reviews = self.review_repository.get_reviews_by_class_id(db, class_id)
        
        # Obtener estadísticas
        average_rating = self.review_repository.get_class_average_rating(db, class_id)
        total_reviews = self.review_repository.get_class_review_count(db, class_id)
        
        # Convertir los objetos Review a objetos ReviewResponse
        review_responses = []
        for review in reviews:
            review_responses.append(ReviewResponse(
                id=review.id,
                class_id=review.class_id,
                user_id=review.user_id,
                rating=review.rating,
                comment=review.comment,
                created_at=review.created_at,
                updated_at=review.updated_at
            ))
        
        # Crear y retornar la respuesta
        return ReviewsByClass(
            class_id=class_id,
            average_rating=average_rating,
            total_reviews=total_reviews,
            reviews=review_responses
        )
    
    def get_reviews_by_user_id(self, db: Session, user_id: int) -> List[Review]:
        """Obtiene todas las reviews hechas por un usuario específico"""
        # Verificar si el usuario existe
        user = users_repository.get_user(db, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"El usuario con ID {user_id} no existe"
            )
        
        return self.review_repository.get_reviews_by_user_id(db, user_id)
    
    def update_review(self, db: Session, review_id: int, review_update: ReviewUpdate, user_id: int) -> Review:
        """Actualiza una review existente"""
        # Obtener la review
        review = self.review_repository.get_review_by_id(db, review_id)
        if not review:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"La review con ID {review_id} no existe"
            )
        
        # Verificar si el usuario es dueño de la review
        if review.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes permiso para actualizar esta review"
            )
        
        # Actualizar la review
        updated_review = self.review_repository.update_review(db, review_id, review_update)
        if not updated_review:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Error al actualizar la review"
            )
        
        return updated_review
    
    def delete_review(self, db: Session, review_id: int, user_id: int) -> Dict[str, Any]:
        """Elimina una review existente"""
        # Obtener la review
        review = self.review_repository.get_review_by_id(db, review_id)
        if not review:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"La review con ID {review_id} no existe"
            )
        
        # Verificar si el usuario es dueño de la review
        if review.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes permiso para eliminar esta review"
            )
        
        # Eliminar la review
        deleted = self.review_repository.delete_review(db, review_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Error al eliminar la review"
            )
        
        return {"message": "Review eliminada exitosamente"}
