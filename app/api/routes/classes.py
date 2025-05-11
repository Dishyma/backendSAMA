from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Path, File, UploadFile, Form
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User, UserRole
from app.schemas.class_schema import Class, ClassCreate, ClassUpdate, ClassWithSlots, ClassSlot, ClassSlotCreate, ClassSlotUpdate, ClassSlotBulkCreate, ClassWithBookedSlots
from app.services.class_service import ClassService
from app.core.firebase import upload_file_to_firebase

router = APIRouter()
class_service = ClassService()

# Classes endpoints
@router.get("/", response_model=List[Class])
def get_classes(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    teacher_id: Optional[int] = None,
    price_min: Optional[float] = None,
    price_max: Optional[float] = None,
    class_type: Optional[str] = None,
):
    """
    Get a paginated list of all classes with optional filters.
    
    Filters available:
    - category: Filter by class category
    - teacher_id: Filter by specific teacher
    - price_min/price_max: Filter by price range
    - class_type: Filter by type of class
    
    This endpoint is publicly accessible.
    """
    filters = {
        "category": category,
        "teacher_id": teacher_id,
        "price_min": price_min,
        "price_max": price_max,
        "class_type": class_type
    }
    return class_service.get_classes(db, skip, limit, filters)

@router.get("/teacher/{teacher_id}", response_model=List[Class])
def get_teacher_classes(
    teacher_id: int = Path(..., title="The ID of the teacher"),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user)
):
    """
    Get all classes taught by a specific teacher.
    
    Returns a paginated list of classes for the specified teacher.
    This endpoint requires authentication but is accessible to all authenticated users.
    """
    filters = {"teacher_id": teacher_id}
    return class_service.get_classes(db, skip, limit, filters)

@router.get("/my-classes", response_model=List[Class])
def get_my_classes(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user)
):
    """
    Get all classes for the authenticated teacher.
    
    Returns a paginated list of all classes where the current user is the teacher.
    Requires teacher role authentication.
    """
    # Check if user has teacher role
    has_teacher_role = any(role.name == "teacher" for role in current_user.roles)
    if not has_teacher_role:
        raise HTTPException(status_code=403, detail="Only teachers can access their classes")
    
    filters = {"teacher_id": current_user.id}
    return class_service.get_classes(db, skip, limit, filters)

@router.get("/my-bookings", response_model=List[ClassWithBookedSlots])
def get_my_booked_classes(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user)
):
    """
    Get all classes with booked slots for the current student.
    
    Returns a list of classes where the authenticated user has booked slots,
    including details about the booked slots.
    Requires student role authentication.
    """
    return class_service.get_classes_with_booked_slots_by_student(db, current_user.id, skip, limit)

@router.get("/location", response_model=List[Class])
def search_classes_by_location(
    latitude: float = Query(..., title="Latitude"),
    longitude: float = Query(..., title="Longitude"),
    radius: float = Query(10.0, title="Search radius in kilometers"),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """
    Search for classes near a specific location.
    
    Returns classes within the specified radius (in kilometers) of the given coordinates.
    This endpoint is publicly accessible.
    Default radius is 10km if not specified.
    """
    return class_service.search_classes_by_location(db, latitude, longitude, radius, skip, limit)

@router.get("/{class_id}", response_model=ClassWithSlots)
def get_class(
    class_id: int = Path(..., title="The ID of the class to get"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get detailed information about a specific class.
    
    Returns complete class information including available slots.
    This endpoint requires authentication but is accessible to all authenticated users.
    """
    db_class = class_service.get_class_with_slots(db, class_id)
    if not db_class:
        raise HTTPException(status_code=404, detail="Class not found")
    return db_class

@router.post("/", response_model=Class)
def create_class(
    class_data: ClassCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new class.
    
    Creates a new class with the provided details.
    Requires teacher role authentication.
    The authenticated user will be set as the teacher of the class.
    """
    # Check if user has teacher role
    has_teacher_role = any(role.name == "teacher" for role in current_user.roles)
    if not has_teacher_role:
        raise HTTPException(status_code=403, detail="Only teachers can create classes")
    
    return class_service.create_class(db, class_data, current_user.id)

@router.put("/{class_id}", response_model=Class)
def update_class(
    class_id: int,
    class_data: ClassUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Update a class (teacher only, must be the owner)
    """
    # Check if class exists and user is the owner
    db_class = class_service.get_class(db, class_id)
    if not db_class:
        raise HTTPException(status_code=404, detail="Class not found")
    
    if db_class.teacher_id != current_user.id:
        # Check if user is admin
        is_admin = any(role.name == "admin" for role in current_user.roles)
        if not is_admin:
            raise HTTPException(status_code=403, detail="You can only update your own classes")
    
    updated_class = class_service.update_class(db, class_id, class_data)
    if not updated_class:
        raise HTTPException(status_code=404, detail="Class not found")
    
    return updated_class

@router.delete("/{class_id}")
def delete_class(
    class_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete a class (teacher only, must be the owner)
    """
    # Check if class exists and user is the owner
    db_class = class_service.get_class(db, class_id)
    if not db_class:
        raise HTTPException(status_code=404, detail="Class not found")
    
    if db_class.teacher_id != current_user.id:
        # Check if user is admin
        is_admin = any(role.name == "admin" for role in current_user.roles)
        if not is_admin:
            raise HTTPException(status_code=403, detail="You can only delete your own classes")
    
    result = class_service.delete_class(db, class_id)
    if not result:
        raise HTTPException(status_code=404, detail="Class not found")
    
    return {"message": "Class deleted successfully"}

# Class slots endpoints
@router.get("/{class_id}/slots", response_model=List[ClassSlot])
def get_class_slots(
    class_id: int,
    available_only: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all slots for a specific class.
    
    Returns a list of all slots associated with the class.
    Optional parameter to filter only available slots.
    This endpoint requires authentication but is accessible to all authenticated users.
    """
    # Check if class exists
    db_class = class_service.get_class(db, class_id)
    if not db_class:
        raise HTTPException(status_code=404, detail="Class not found")
    
    return class_service.get_class_slots(db, class_id, available_only)

@router.get("/{class_id}/slots/{slot_id}", response_model=ClassSlot)
def get_class_slot(
    class_id: int,
    slot_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get detailed information about a specific class slot.
    
    Returns complete information about a specific slot of a class.
    This endpoint requires authentication but is accessible to all authenticated users.
    """
    # Check if class exists
    db_class = class_service.get_class(db, class_id)
    if not db_class:
        raise HTTPException(status_code=404, detail="Class not found")
    
    # Get slot
    slot = class_service.get_slot(db, slot_id)
    if not slot or slot.class_id != class_id:
        raise HTTPException(status_code=404, detail="Slot not found")
    
    return slot

@router.post("/{class_id}/slots", response_model=ClassSlot)
def create_class_slot(
    class_id: int,
    slot_data: ClassSlotCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new slot for a class.
    
    Creates a new time slot for an existing class.
    Requires teacher role authentication and must be the owner of the class.
    """
    # Check if class exists and user is the owner
    db_class = class_service.get_class(db, class_id)
    if not db_class:
        raise HTTPException(status_code=404, detail="Class not found")
    
    if db_class.teacher_id != current_user.id:
        # Check if user is admin
        is_admin = any(role.name == "admin" for role in current_user.roles)
        if not is_admin:
            raise HTTPException(status_code=403, detail="You can only create slots for your own classes")
    
    return class_service.create_slot(db, slot_data, class_id)

@router.post("/{class_id}/slots/bulk", response_model=List[ClassSlot])
def create_class_slots_bulk(
    class_id: int,
    slots_data: ClassSlotBulkCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create multiple slots at once for a class.

    Bulk creation of time slots for an existing class.
    Requires teacher role authentication and must be the owner of the class.

    Request body format:
    {
        "slots": [
            {
                "start_time": "2023-05-01T10:00:00",
                "end_time": "2023-05-01T11:00:00"
            }
        ]
    }
    """
    # Check if class exists and user is the owner
    db_class = class_service.get_class(db, class_id)
    if not db_class:
        raise HTTPException(status_code=404, detail="Class not found")
    
    if db_class.teacher_id != current_user.id:
        # Check if user is admin
        is_admin = any(role.name == "admin" for role in current_user.roles)
        if not is_admin:
            raise HTTPException(status_code=403, detail="You can only create slots for your own classes")
    
    # Create slots in bulk
    created_slots = class_service.create_slots_bulk(db, slots_data.slots, class_id)
    return created_slots

@router.put("/{class_id}/slots/{slot_id}", response_model=ClassSlot)
def update_class_slot(
    class_id: int,
    slot_id: int,
    slot_data: ClassSlotUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Update a class slot.
    
    Modify the details of an existing class slot.
    Requires teacher role authentication and must be the owner of the class.
    """
    # Check if class exists and user is the owner
    db_class = class_service.get_class(db, class_id)
    if not db_class:
        raise HTTPException(status_code=404, detail="Class not found")
    
    if db_class.teacher_id != current_user.id:
        # Check if user is admin
        is_admin = any(role.name == "admin" for role in current_user.roles)
        if not is_admin:
            raise HTTPException(status_code=403, detail="You can only update slots for your own classes")
    
    # Check if slot exists and belongs to the class
    slot = class_service.get_slot(db, slot_id)
    if not slot or slot.class_id != class_id:
        raise HTTPException(status_code=404, detail="Slot not found")
    
    updated_slot = class_service.update_slot(db, slot_id, slot_data)
    if not updated_slot:
        raise HTTPException(status_code=404, detail="Slot not found")
    
    return updated_slot

@router.delete("/{class_id}/slots/{slot_id}")
def delete_class_slot(
    class_id: int,
    slot_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete a class slot.
    
    Remove an existing slot from a class.
    Requires teacher role authentication and must be the owner of the class,
    or admin role authentication.
    """
    # Check if class exists and user is the owner
    db_class = class_service.get_class(db, class_id)
    if not db_class:
        raise HTTPException(status_code=404, detail="Class not found")
    
    if db_class.teacher_id != current_user.id:
        # Check if user is admin
        is_admin = any(role.name == "admin" for role in current_user.roles)
        if not is_admin:
            raise HTTPException(status_code=403, detail="You can only delete slots for your own classes")
    
    # Check if slot exists and belongs to the class
    slot = class_service.get_slot(db, slot_id)
    if not slot or slot.class_id != class_id:
        raise HTTPException(status_code=404, detail="Slot not found")
    
    result = class_service.delete_slot(db, slot_id)
    if not result:
        raise HTTPException(status_code=404, detail="Slot not found")
    
    return {"message": "Slot deleted successfully"}

@router.post("/{class_id}/upload-images", response_model=Class)
async def upload_class_images(
    class_id: int,
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Upload images for a class.
    
    Upload up to 5 images for a class. Images will be stored in Firebase storage.
    Requires teacher role authentication and must be the owner of the class,
    or admin role authentication.
    
    Restrictions:
    - Maximum 5 images per class (including existing ones)
    - Only image files are allowed (JPEG, PNG, etc.)
    """
    # Verificar que la clase exista y el usuario sea el propietario
    db_class = class_service.get_class(db, class_id)
    if not db_class:
        raise HTTPException(status_code=404, detail="Clase no encontrada")
    
    # Verificar que el usuario actual sea el propietario de la clase
    if db_class.teacher_id != current_user.id:
        # Verificar si el usuario es administrador
        is_admin = any(role.name == "admin" for role in current_user.roles)
        if not is_admin:
            raise HTTPException(status_code=403, detail="Solo el profesor propietario puede subir imágenes para esta clase")
    
    # Obtener las imágenes actuales de la clase
    current_images = db_class.images if hasattr(db_class, 'images') else []
    
    # Verificar que no exceda el límite de 5 imágenes
    if len(current_images) + len(files) > 5:
        raise HTTPException(
            status_code=400, 
            detail=f"Una clase no puede tener más de 5 imágenes. Actualmente tiene {len(current_images)} imágenes."
        )
    
    # Validar que sean archivos de imagen
    for file in files:
        if not file.content_type.startswith("image/"):
            raise HTTPException(
                status_code=400,
                detail=f"El archivo {file.filename} no es una imagen. Solo se permiten archivos de imagen (JPEG, PNG, etc.)"
            )
    
    # Subir las imágenes a Firebase
    image_urls = []
    try:
        for file in files:
            image_url = await upload_file_to_firebase(
                file, 
                folder=f"class_images/{class_id}"
            )
            image_urls.append(image_url)
        
        # Actualizar las imágenes de la clase
        updated_images = current_images + image_urls
        update_data = ClassUpdate(images=updated_images)
        updated_class = class_service.update_class(db, class_id, update_data)
        
        return updated_class
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al subir las imágenes: {str(e)}"
        )
