from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.student import Student
from app.models.user import User, UserRole
from app.schemas.student import StudentCreate, StudentResponse, StudentUpdate
from app.dependencies import admin_only, get_current_user
from app.utils.security import hash_password

router = APIRouter(prefix="/students", tags=["Students"])

# មើលបញ្ជីសិស្សទាំងអស់ (Admin អាចមើលបាន)
@router.get("/", response_model=List[StudentResponse])
def get_students(db: Session = Depends(get_db), current_user = Depends(admin_only)):
    students = db.query(Student).all()
    return students

# បង្កើតសិស្សថ្មី (Admin អាចបង្កើតបាន)
@router.post("/", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def create_student(
    data: StudentCreate, 
    db: Session = Depends(get_db),
    current_user = Depends(admin_only)
):
    # 1. ពិនិត្យមើលក្រែងលោមានអ្នកប្រើ Email នេះរួចហើយ
    existing_user = db.query(User).filter(User.email == data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # 2. ពិនិត្យមើលក្រែងលោលេខសម្គាល់សិស្ស (Student ID) ជាន់គ្នា
    existing_student = db.query(Student).filter(Student.student_id == data.student_id).first()
    if existing_student:
        raise HTTPException(status_code=400, detail="Student ID already exists")

    # 3. បង្កើតគណនី (User Account) ជាមុនសិន
    new_user = User(
        email=data.email,
        password_hash=hash_password(data.password),
        role=UserRole.student # កំណត់ Role ជាសិស្ស
    )
    db.add(new_user)
    db.flush() # flush ដើម្បីឲ្យ Database បង្កើត ID របស់ User ជាមុន តែមិនទាន់ save ផ្តាច់

    # 4. បង្កើត Profile សិស្ស ដោយភ្ជាប់ជាមួយ User ID ថ្មីខាងលើ
    new_student = Student(
        user_id=new_user.id, # ភ្ជាប់គ្នាត្រង់នេះ
        student_id=data.student_id,
        first_name=data.first_name,
        last_name=data.last_name,
        date_of_birth=data.date_of_birth,
        class_id=data.class_id,
        photo_url=data.photo_url
    )
    db.add(new_student)
    
    # 5. Save ផ្តាច់ចូល Database ទាំង ២
    db.commit()
    db.refresh(new_student)
    
    return new_student

# លុបសិស្ស (Admin only)
@router.delete("/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(
    student_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(admin_only)
):
    db_student = db.query(Student).filter(Student.id == student_id).first()
    if not db_student:
        raise HTTPException(status_code=404, detail="Student not found")
        
    # ដោយសារសិស្សភ្ជាប់ជាមួយ User យើងត្រូវលុប User ចោលដែរ (វានឹងលុប Profile សិស្សដោយស្វ័យប្រវត្តិ បើយើង set cascade ល្អ)
    # តែដើម្បីសុវត្ថិភាព យើងលុប Profile សិន រួចលុប User តាមក្រោយ
    user_id = db_student.user_id
    db.delete(db_student)
    
    db_user = db.query(User).filter(User.id == user_id).first()
    if db_user:
        db.delete(db_user)
        
    db.commit()
    return None
