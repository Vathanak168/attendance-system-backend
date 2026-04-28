from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, date, time
from typing import List

from app.database import get_db
from app.models.attendance import Attendance, AttendanceStatus
from app.schemas.attendance import AttendanceCheckIn, AttendanceResponse, AttendanceResult
from app.dependencies import get_current_user, admin_only

router = APIRouter(prefix="/attendance", tags=["Attendance"])

# កំណត់ម៉ោងដែលចាត់ទុកថាយឺត (ឧ. ម៉ោង 8:00 ព្រឹក)
LATE_THRESHOLD = time(8, 0, 0)

@router.post("/checkin", response_model=AttendanceResult)
def check_in(
    data: AttendanceCheckIn = AttendanceCheckIn(), # អាចមិនបញ្ជូនអ្វីមកសោះក៏បាន
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user) # Guard: ទាមទារឲ្យ Login
):
    # 1. យកកាលបរិច្ឆេទ និងម៉ោងបច្ចុប្បន្ន
    now = datetime.now()
    current_date = now.date()
    current_time = now.time()

    # 2. ឆែកមើលថាតើគាត់ធ្លាប់ Scan ថ្ងៃនេះហើយឬនៅ?
    existing_attendance = db.query(Attendance).filter(
        Attendance.user_id == current_user.id,
        Attendance.date == current_date
    ).first()

    if existing_attendance:
        # បើធ្លាប់ Scan ហើយ តែអត់ទាន់មាន check_out_time -> ធ្វើការ Check-out
        if existing_attendance.check_out_time is None:
            existing_attendance.check_out_time = now
            if data.notes:
                # បន្ថែម notes ថ្មីបើមាន
                existing_attendance.notes = f"{existing_attendance.notes or ''} | Check-out: {data.notes}".strip(' |')
            db.commit()
            db.refresh(existing_attendance)
            
            return AttendanceResult(
                message="Check-out successful! See you tomorrow.",
                status=existing_attendance.status,
                check_in_time=existing_attendance.check_in_time,
                attendance_record=existing_attendance
            )
        else:
            # បើមានទាំង check_in និង check_out ហើយ -> លោត Error
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You have already checked out for today."
            )

    # 3. គណនាថាតើមកទាន់ពេល ឬ យឺត? (សម្រាប់ Check-in)
    status_enum = AttendanceStatus.present
    message = "Check-in successful! Have a great day."
    
    if current_time > LATE_THRESHOLD:
        status_enum = AttendanceStatus.late
        message = "You are late! Please try to be on time tomorrow."

    # 4. បង្កើតកំណត់ត្រាចូលក្នុង Database (Check-in)
    new_attendance = Attendance(
        user_id=current_user.id,
        date=current_date,
        check_in_time=now,
        status=status_enum,
        notes=data.notes
    )
    db.add(new_attendance)
    db.commit()
    db.refresh(new_attendance)

    # 5. បញ្ជូនលទ្ធផលទៅកាន់ទូរស័ព្ទរបស់គាត់វិញ
    return AttendanceResult(
        message=message,
        status=status_enum,
        check_in_time=now,
        attendance_record=new_attendance
    )

# សម្រាប់មើលប្រវត្តិវត្តមានរបស់ខ្លួនឯង
@router.get("/my-history", response_model=List[AttendanceResponse])
def get_my_attendance_history(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    history = db.query(Attendance).filter(
        Attendance.user_id == current_user.id
    ).order_by(Attendance.date.desc()).all()
    
    return history

# សម្រាប់ Admin មើលរបាយការណ៍វត្តមានសរុបប្រចាំថ្ងៃ (Dashboard)
@router.get("/report/daily", response_model=List[AttendanceResponse])
def get_daily_attendance_report(
    target_date: date = None,
    db: Session = Depends(get_db),
    current_user = Depends(admin_only) # Guard: ទាមទារ Admin
):
    if target_date is None:
        target_date = datetime.now().date()
        
    records = db.query(Attendance).filter(
        Attendance.date == target_date
    ).order_by(Attendance.check_in_time.desc()).all()
    
    return records
