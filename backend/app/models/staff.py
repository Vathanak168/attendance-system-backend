import uuid
from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base

class Staff(Base):
    __tablename__ = "staff"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # ភ្ជាប់ទៅកាន់ table users (One-to-One)
    user_id = Column(String(36), ForeignKey("users.id"), unique=True, nullable=False)
    
    # លេខសម្គាល់បុគ្គលិក (ឧ. STF-2024-001)
    staff_id = Column(String, unique=True, index=True, nullable=False)
    
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    
    # ផ្នែកការងារ
    department = Column(String, nullable=True)
    
    # តួនាទី
    position = Column(String, nullable=True)

    # Relationships
    user = relationship("User", backref="staff_profile")
