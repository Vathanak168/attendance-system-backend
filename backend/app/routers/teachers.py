from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.teacher import Teacher
from app.models.user import User, UserRole
from app.schemas.teacher import TeacherCreate, TeacherResponse, TeacherUpdate
from app.dependencies import admin_only, get_current_user
from app.utils.security import hash_password

router = APIRouter(prefix="/teachers", tags=["Teachers"])

# មើលបញ្ជីគ្រូទាំងអស់ (Admin អាចមើលបាន)
@router.get("/", response_model=List[TeacherResponse])
def get_teachers(db: Session = Depends(get_db), current_user = Depends(admin_only)):
    teachers = db.query(Teacher).all()
    return teachers

# បង្កើតគ្រូថ្មី (Admin អាចបង្កើតបាន)
@router.post("/", response_model=TeacherResponse, status_code=status.HTTP_201_CREATED)
def create_teacher(
    data: TeacherCreate, 
    db: Session = Depends(get_db),
    current_user = Depends(admin_only)
):
    # 1. ពិនិត្យមើល Email ជាន់គ្នា
    existing_user = db.query(User).filter(User.email == data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # 2. ពិនិត្យមើល Teacher ID ជាន់គ្នា
    existing_teacher = db.query(Teacher).filter(Teacher.teacher_id == data.teacher_id).first()
    if existing_teacher:
        raise HTTPException(status_code=400, detail="Teacher ID already exists")

    # 3. បង្កើតគណនី (User Account) សម្រាប់គ្រូ
    new_user = User(
        email=data.email,
        password_hash=hash_password(data.password),
        role=UserRole.teacher # កំណត់ Role ជាគ្រូ
    )
    db.add(new_user)
    db.flush() 

    # 4. បង្កើត Profile គ្រូ
    new_teacher = Teacher(
        user_id=new_user.id,
        teacher_id=data.teacher_id,
        first_name=data.first_name,
        last_name=data.last_name,
        subject=data.subject
    )
    db.add(new_teacher)
    
    # 5. Save ផ្តាច់ចូល Database
    db.commit()
    db.refresh(new_teacher)
    
    return new_teacher

# លុបគ្រូ (Admin only)
@router.delete("/{teacher_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_teacher(
    teacher_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(admin_only)
):
    db_teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not db_teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
        
    user_id = db_teacher.user_id
    db.delete(db_teacher)
    
    db_user = db.query(User).filter(User.id == user_id).first()
    if db_user:
        db.delete(db_user)
        
    db.commit()
    return None
