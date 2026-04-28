import uuid
from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base

class Class(Base):
    __tablename__ = "classes"

    # ID របស់ថ្នាក់ (ប្រើ UUID ជា String ដើម្បី match ជាមួយ user.py)
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # ឈ្មោះថ្នាក់ (ឧទាហរណ៍: Grade 10A)
    name = Column(String, nullable=False)
    
    # កម្រិតថ្នាក់ (ឧទាហរណ៍: 10)
    grade = Column(String, nullable=False)
    
    # ឆ្នាំសិក្សា (ឧទាហរណ៍: 2023-2024)
    academic_year = Column(String, nullable=False)
    
    # គ្រូបន្ទុកថ្នាក់ (Homeroom Teacher)
    teacher_id = Column(String(36), ForeignKey("teachers.id"), nullable=True)

    # Relationships (សម្រាប់ទាញទិន្នន័យងាយស្រួលក្នុង Python)
    # ថ្នាក់មួយមានសិស្សច្រើន (One-to-Many)
    students = relationship("Student", back_populates="class_info")
    # ថ្នាក់មួយមានគ្រូបន្ទុកថ្នាក់ម្នាក់
    homeroom_teacher = relationship("Teacher", back_populates="homeroom_class")
