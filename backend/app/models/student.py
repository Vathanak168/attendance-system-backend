import uuid
from sqlalchemy import Column, String, Date, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base

class Student(Base):
    __tablename__ = "students"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # ភ្ជាប់ទៅកាន់ table users (One-to-One)
    user_id = Column(String(36), ForeignKey("users.id"), unique=True, nullable=False)
    
    # លេខសម្គាល់សិស្ស (ឧ. STU-2024-001)
    student_id = Column(String, unique=True, index=True, nullable=False)
    
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    
    # ថ្ងៃខែឆ្នាំកំណើត
    date_of_birth = Column(Date, nullable=True)
    
    # រូបថតសិស្ស (ទុកជា URL ទៅកាន់រូបភាព)
    photo_url = Column(String, nullable=True)

    # ភ្ជាប់ទៅកាន់ table classes ថាតើសិស្សរៀនថ្នាក់ណា (Foreign Key)
    class_id = Column(String(36), ForeignKey("classes.id"), nullable=True)

    # Relationships
    user = relationship("User", backref="student_profile")
    class_info = relationship("Class", back_populates="students")
