from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime
from app.models.attendance import AttendanceStatus

# Schema សម្រាប់ពេល Check-in
class AttendanceCheckIn(BaseModel):
    notes: Optional[str] = None

# Schema សម្រាប់បញ្ជូនទិន្នន័យវត្តមានត្រឡប់ទៅ Frontend វិញ
class AttendanceResponse(BaseModel):
    id: str
    user_id: str
    date: date
    check_in_time: datetime
    check_out_time: Optional[datetime] = None
    status: AttendanceStatus
    notes: Optional[str] = None

    class Config:
        from_attributes = True

# Schema បន្ថែមសម្រាប់បង្ហាញសារ (Message) ពេល Check-in ជោគជ័យ
class AttendanceResult(BaseModel):
    message: str
    status: AttendanceStatus
    check_in_time: datetime
    attendance_record: AttendanceResponse
