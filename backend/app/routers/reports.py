from fastapi import APIRouter, Depends, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, datetime
import io
import csv

from app.database import get_db
from app.models.attendance import Attendance, AttendanceStatus
from app.models.user import User
from app.dependencies import admin_only

router = APIRouter(prefix="/reports", tags=["Reports"])

# 1. ទាញយកសេចក្តីសង្ខេបប្រចាំថ្ងៃ (Daily Summary)
@router.get("/summary/daily")
def get_daily_summary(
    target_date: date = None,
    db: Session = Depends(get_db),
    current_user = Depends(admin_only)
):
    if target_date is None:
        target_date = datetime.now().date()
        
    # រាប់ចំនួនអ្នកដែលបាន Scan ចូល ដោយបែងចែកតាម Status (Present, Late)
    summary = db.query(
        Attendance.status, 
        func.count(Attendance.id).label("count")
    ).filter(
        Attendance.date == target_date
    ).group_by(Attendance.status).all()
    
    # រៀបចំទិន្នន័យឲ្យស្រួលមើល
    result = {
        "date": target_date,
        "total_scanned": 0,
        "present": 0,
        "late": 0
    }
    
    for status, count in summary:
        result[status.value] = count
        result["total_scanned"] += count
        
    return result

# 2. Export របាយការណ៍ចេញជាឯកសារ CSV (បើកក្នុង Excel)
@router.get("/export/csv")
def export_attendance_csv(
    target_date: date = None,
    db: Session = Depends(get_db),
    current_user = Depends(admin_only)
):
    if target_date is None:
        target_date = datetime.now().date()
        
    # ទាញទិន្នន័យ Attendance បូករួមជាមួយព័ត៌មាន Email របស់ User
    records = db.query(Attendance, User.email).join(User, Attendance.user_id == User.id).filter(
        Attendance.date == target_date
    ).order_by(Attendance.check_in_time.desc()).all()
    
    # បង្កើត File CSV ក្នុង Memory (មិនបាច់ Save ចូលកុំព្យូទ័រ Server ទេ)
    stream = io.StringIO()
    csv_writer = csv.writer(stream)
    
    # សរសេរក្បាលតារាង (Headers)
    csv_writer.writerow(["Date", "User Email", "Check-in Time", "Check-out Time", "Status", "Notes"])
    
    # សរសេរទិន្នន័យនីមួយៗ
    for record, email in records:
        check_out = record.check_out_time.strftime("%H:%M:%S") if record.check_out_time else "N/A"
        csv_writer.writerow([
            record.date,
            email,
            record.check_in_time.strftime("%H:%M:%S"),
            check_out,
            record.status.value.upper(),
            record.notes or ""
        ])
        
    # ត្រឡប់ទៅការចាប់ផ្តើមនៃ File វិញ ដើម្បីឲ្យ FastAPI អាចអានបាន
    stream.seek(0)
    
    # បញ្ជូន File ទៅកាន់ Browser ឲ្យ Download
    response = StreamingResponse(iter([stream.getvalue()]), media_type="text/csv")
    response.headers["Content-Disposition"] = f"attachment; filename=attendance_report_{target_date}.csv"
    
    return response
