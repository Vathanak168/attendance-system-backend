import uuid
from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base

class Teacher(Base):
    __tablename__ = "teachers"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # ភ្ជាប់ទៅកាន់ table users (One-to-One)
    user_id = Column(String(36), ForeignKey("users.id"), unique=True, nullable=False)
    
    # លេខសម្គាល់គ្រូ (ឧ. TCH-2024-001)
    teacher_id = Column(String, unique=True, index=True, nullable=False)
    
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    
    # មុខវិជ្ជាឯកទេស
    subject = Column(String, nullable=True)

    # Relationships
    # ទំនាក់ទំនងត្រឡប់ទៅរក User
    user = relationship("User", backref="teacher_profile")
    # ទំនាក់ទំនងទៅរកថ្នាក់ដែលគាត់ធ្វើជាគ្រូបន្ទុក
    homeroom_class = relationship("Class", back_populates="homeroom_teacher")
