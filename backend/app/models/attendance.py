import uuid
import enum
from sqlalchemy import Column, String, Date, DateTime, ForeignKey, Enum, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

# កំណត់ប្រភេទវត្តមាន (Present, Late, Absent, Excused)
class AttendanceStatus(str, enum.Enum):
    present = "present"
    late = "late"
    absent = "absent"
    excused = "excused" # ច្បាប់ឈប់សម្រាក

class Attendance(Base):
    __tablename__ = "attendances"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # អ្នកណាជាអ្នក Scan? (ភ្ជាប់ទៅ table users)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    
    # ថ្ងៃខែឆ្នាំ ដែលបាន Scan (ប្រើកត់សម្គាល់ប្រចាំថ្ងៃ)
    date = Column(Date, default=func.current_date(), nullable=False, index=True)
    
    # ម៉ោង Scan ចូល (Check in)
    check_in_time = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    
    # ម៉ោង Scan ចេញ (Check out - ជាជម្រើសបន្ថែមបើចង់មានពេលចេញ)
    check_out_time = Column(DateTime(timezone=True), nullable=True)
    
    # ស្ថានភាពវត្តមាន (Present/Late)
    status = Column(Enum(AttendanceStatus), nullable=False)
    
    # ចំណាំផ្សេងៗ
    notes = Column(Text, nullable=True)

    # Relationships
    user = relationship("User", backref="attendances")
