from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.review import Review
from app.models.class_model import Class
from app.schemas.review_schema import ReviewCreate, ReviewUpdate


class ReviewRepository:
    def create_review(self, db: Session, review: ReviewCreate, user_id: int) -> Review:
        """Crea una nueva review en la base de datos"""
        db_review = Review(
            class_id=review.class_id,
            user_id=user_id,
            rating=review.rating,
            comment=review.comment
        )
        db.add(db_review)
        db.commit()
        db.refresh(db_review)
        return db_review

    def get_review_by_id(self, db: Session, review_id: int) -> Optional[Review]:
        """Obtiene una review por su ID"""
        return db.query(Review).filter(Review.id == review_id).first()

    def get_reviews_by_class_id(self, db: Session, class_id: int) -> List[Review]:
        """Obtiene todas las reviews para una clase específica"""
        return db.query(Review).filter(Review.class_id == class_id).all()

    def get_reviews_by_user_id(self, db: Session, user_id: int) -> List[Review]:
        """Obtiene todas las reviews hechas por un usuario específico"""
        return db.query(Review).filter(Review.user_id == user_id).all()

    def get_review_by_user_and_class(self, db: Session, user_id: int, class_id: int) -> Optional[Review]:
        """Verifica si un usuario ya ha hecho una review para una clase específica"""
        return db.query(Review).filter(
            Review.user_id == user_id,
            Review.class_id == class_id
        ).first()

    def update_review(self, db: Session, review_id: int, review_update: ReviewUpdate) -> Optional[Review]:
        """Actualiza una review existente"""
        db_review = self.get_review_by_id(db, review_id)
        if not db_review:
            return None

        update_data = review_update.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_review, key, value)

        db.commit()
        db.refresh(db_review)
        return db_review

    def delete_review(self, db: Session, review_id: int) -> bool:
        """Elimina una review por su ID"""
        db_review = self.get_review_by_id(db, review_id)
        if not db_review:
            return False

        db.delete(db_review)
        db.commit()
        return True

    def get_class_average_rating(self, db: Session, class_id: int) -> float:
        """Obtiene el promedio de calificaciones para una clase"""
        result = db.query(func.avg(Review.rating)).filter(Review.class_id == class_id).scalar()
        return float(result) if result else 0.0

    def get_class_review_count(self, db: Session, class_id: int) -> int:
        """Obtiene el número de reviews para una clase"""
        return db.query(Review).filter(Review.class_id == class_id).count()

    def check_if_user_can_review(self, db: Session, user_id: int, class_id: int) -> bool:
        """
        Verifica si un usuario puede dejar una review para una clase específica
        (por ejemplo, si ha tomado la clase o si ya ha dejado una review)
        """
        # Verificar si el usuario ya ha dejado una review para esta clase
        existing_review = self.get_review_by_user_and_class(db, user_id, class_id)
        if existing_review:
            return False
            
        # Aquí se podría agregar lógica adicional para verificar si el usuario ha tomado la clase
        # Por ejemplo, verificar en las reservas completadas
        
        return True
