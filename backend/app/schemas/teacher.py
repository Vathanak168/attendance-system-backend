from pydantic import BaseModel
from typing import Optional

# Base Schema មាន Field រួមគ្នា
class TeacherBase(BaseModel):
    teacher_id: str           # លេខសម្គាល់គ្រូ (ឧ. TCH-001)
    first_name: str           # នាមត្រកូល
    last_name: str            # នាមខ្លួន
    subject: Optional[str] = None # មុខវិជ្ជាឯកទេស (បើមាន)

# ពេល Create គ្រូថ្មី យើងទាមទារបង្កើត User Account ផងដែរ
class TeacherCreate(TeacherBase):
    email: str                # អ៊ីមែលសម្រាប់គ្រូ Login
    password: str             # លេខសម្ងាត់សម្រាប់គ្រូ Login

# ពេល Update ទិន្នន័យគ្រូ
class TeacherUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    subject: Optional[str] = None

# ពេលបញ្ជូនទិន្នន័យគ្រូត្រឡប់ទៅ Frontend
class TeacherResponse(TeacherBase):
    id: str
    user_id: str

    class Config:
        from_attributes = True
