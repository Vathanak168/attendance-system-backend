from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.class_ import Class
from app.schemas.class_ import ClassCreate, ClassResponse, ClassUpdate
from app.dependencies import admin_only, get_current_user

router = APIRouter(prefix="/classes", tags=["Classes"])

# មើលបញ្ជីថ្នាក់រៀនទាំងអស់ (អ្នក Login គ្រប់គ្នាអាចមើលបាន)
@router.get("/", response_model=List[ClassResponse])
def get_classes(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    classes = db.query(Class).all()
    return classes

# បង្កើតថ្នាក់រៀនថ្មី (មានតែ Admin ទេដែលអាចបង្កើតបាន)
@router.post("/", response_model=ClassResponse, status_code=status.HTTP_201_CREATED)
def create_class(
    data: ClassCreate, 
    db: Session = Depends(get_db),
    current_user = Depends(admin_only)  # Guard ថាមានតែ Admin
):
    # Check ក្រែងលោមានឈ្មោះថ្នាក់នេះហើយក្នុងឆ្នាំសិក្សាតែមួយ
    existing_class = db.query(Class).filter(
        Class.name == data.name,
        Class.academic_year == data.academic_year
    ).first()
    
    if existing_class:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Class already exists for this academic year"
        )
        
    new_class = Class(**data.model_dump())
    db.add(new_class)
    db.commit()
    db.refresh(new_class)
    return new_class

# លុបថ្នាក់រៀន (Admin only)
@router.delete("/{class_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_class(
    class_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(admin_only)
):
    db_class = db.query(Class).filter(Class.id == class_id).first()
    if not db_class:
        raise HTTPException(status_code=404, detail="Class not found")
        
    db.delete(db_class)
    db.commit()
    return None
