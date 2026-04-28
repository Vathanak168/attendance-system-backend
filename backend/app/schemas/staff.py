from pydantic import BaseModel
from typing import Optional

# Base Schema មាន Field រួមគ្នា
class StaffBase(BaseModel):
    staff_id: str             # លេខសម្គាល់បុគ្គលិក (ឧ. STF-001)
    first_name: str           # នាមត្រកូល
    last_name: str            # នាមខ្លួន
    department: Optional[str] = None # ផ្នែកការងារ
    position: Optional[str] = None   # តួនាទី

# ពេល Create បុគ្គលិកថ្មី យើងទាមទារបង្កើត User Account ផងដែរ
class StaffCreate(StaffBase):
    email: str                # អ៊ីមែលសម្រាប់បុគ្គលិក Login
    password: str             # លេខសម្ងាត់សម្រាប់បុគ្គលិក Login

# ពេល Update ទិន្នន័យបុគ្គលិក
class StaffUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    department: Optional[str] = None
    position: Optional[str] = None

# ពេលបញ្ជូនទិន្នន័យបុគ្គលិកត្រឡប់ទៅ Frontend
class StaffResponse(StaffBase):
    id: str
    user_id: str

    class Config:
        from_attributes = True
