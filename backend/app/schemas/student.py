from pydantic import BaseModel
from typing import Optional
from datetime import date

# Base Schema មាន Field រួមគ្នា
class StudentBase(BaseModel):
    student_id: str           # លេខសម្គាល់សិស្ស (ឧ. STU-001)
    first_name: str           # នាមត្រកូល
    last_name: str            # នាមខ្លួន
    date_of_birth: Optional[date] = None # ថ្ងៃខែឆ្នាំកំណើត
    photo_url: Optional[str] = None      # តំណភ្ជាប់រូបថតសិស្ស
    class_id: Optional[str] = None       # ID របស់ថ្នាក់រៀន

# ពេល Create សិស្សថ្មី យើងត្រូវទាមទារឲ្យមានការបង្កើត User Account ឲ្យគាត់ផងដែរ
class StudentCreate(StudentBase):
    email: str                # អ៊ីមែលសម្រាប់សិស្ស Login
    password: str             # លេខសម្ងាត់សម្រាប់សិស្ស Login

# ពេល Update ទិន្នន័យសិស្ស
class StudentUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    photo_url: Optional[str] = None
    class_id: Optional[str] = None

# ពេលបញ្ជូនទិន្នន័យសិស្សត្រឡប់ទៅ Frontend
class StudentResponse(StudentBase):
    id: str
    user_id: str

    class Config:
        from_attributes = True
