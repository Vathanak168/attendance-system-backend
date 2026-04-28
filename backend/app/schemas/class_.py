from pydantic import BaseModel
from typing import Optional

# Base Schema មាន Field ដែលប្រើប្រាស់រួមគ្នា
class ClassBase(BaseModel):
    name: str             # ឈ្មោះថ្នាក់ ឧ. Grade 10A
    grade: str            # កម្រិតថ្នាក់ ឧ. 10
    academic_year: str    # ឆ្នាំសិក្សា ឧ. 2023-2024
    teacher_id: Optional[str] = None  # ID របស់គ្រូបន្ទុកថ្នាក់ (អាចអត់មានសិនក៏បាន)

# Schema សម្រាប់ពេល Create (ទទួលពី Client)
class ClassCreate(ClassBase):
    pass

# Schema សម្រាប់ពេល Update
class ClassUpdate(BaseModel):
    name: Optional[str] = None
    grade: Optional[str] = None
    academic_year: Optional[str] = None
    teacher_id: Optional[str] = None

# Schema សម្រាប់ពេល Response (បញ្ជូនទៅ Client វិញ)
class ClassResponse(ClassBase):
    id: str

    class Config:
        from_attributes = True  # អនុញ្ញាតឲ្យបំប្លែងពី SQLAlchemy Model ទៅជា Pydantic Model ដោយស្វ័យប្រវត្តិ
