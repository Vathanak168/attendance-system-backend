from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.staff import Staff
from app.models.user import User, UserRole
from app.schemas.staff import StaffCreate, StaffResponse, StaffUpdate
from app.dependencies import admin_only, get_current_user
from app.utils.security import hash_password

router = APIRouter(prefix="/staff", tags=["Staff"])

# មើលបញ្ជីបុគ្គលិកទាំងអស់ (Admin អាចមើលបាន)
@router.get("/", response_model=List[StaffResponse])
def get_staffs(db: Session = Depends(get_db), current_user = Depends(admin_only)):
    staffs = db.query(Staff).all()
    return staffs

# បង្កើតបុគ្គលិកថ្មី (Admin អាចបង្កើតបាន)
@router.post("/", response_model=StaffResponse, status_code=status.HTTP_201_CREATED)
def create_staff(
    data: StaffCreate, 
    db: Session = Depends(get_db),
    current_user = Depends(admin_only)
):
    # 1. ពិនិត្យមើល Email ជាន់គ្នា
    existing_user = db.query(User).filter(User.email == data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # 2. ពិនិត្យមើល Staff ID ជាន់គ្នា
    existing_staff = db.query(Staff).filter(Staff.staff_id == data.staff_id).first()
    if existing_staff:
        raise HTTPException(status_code=400, detail="Staff ID already exists")

    # 3. បង្កើតគណនី (User Account) សម្រាប់បុគ្គលិក
    new_user = User(
        email=data.email,
        password_hash=hash_password(data.password),
        role=UserRole.staff # កំណត់ Role ជាបុគ្គលិក
    )
    db.add(new_user)
    db.flush() 

    # 4. បង្កើត Profile បុគ្គលិក
    new_staff = Staff(
        user_id=new_user.id,
        staff_id=data.staff_id,
        first_name=data.first_name,
        last_name=data.last_name,
        department=data.department,
        position=data.position
    )
    db.add(new_staff)
    
    # 5. Save ផ្តាច់ចូល Database
    db.commit()
    db.refresh(new_staff)
    
    return new_staff

# លុបបុគ្គលិក (Admin only)
@router.delete("/{staff_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_staff(
    staff_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(admin_only)
):
    db_staff = db.query(Staff).filter(Staff.id == staff_id).first()
    if not db_staff:
        raise HTTPException(status_code=404, detail="Staff not found")
        
    user_id = db_staff.user_id
    db.delete(db_staff)
    
    db_user = db.query(User).filter(User.id == user_id).first()
    if db_user:
        db.delete(db_user)
        
    db.commit()
    return None
