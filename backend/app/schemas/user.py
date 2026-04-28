from pydantic import BaseModel, EmailStr, field_validator
from datetime import datetime
from app.models.user import UserRole


# ── Request Schemas (Client → Server) ────────────────────────────────

class UserCreate(BaseModel):
    """Schema សម្រាប់ Register user ថ្មី"""
    email: EmailStr                    # validate email format ដោយស្វ័យប្រវត្តិ
    password: str
    role: UserRole = UserRole.student  # default = student

    @field_validator("password")
    @classmethod
    def password_must_be_strong(cls, v: str) -> str:
        """Password ត្រូវ 8+ characters"""
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


class UserUpdate(BaseModel):
    """Schema សម្រាប់ Update user (fields ទាំងអស់ optional)"""
    email: EmailStr | None = None
    role: UserRole | None = None
    is_active: bool | None = None


class LoginRequest(BaseModel):
    """Schema សម្រាប់ Login"""
    email: EmailStr
    password: str


# ── Response Schemas (Server → Client) ───────────────────────────────

class UserResponse(BaseModel):
    """Schema សម្រាប់ return user data ទៅ client
    ⚠️ password_hash មិន include ទេ — NEVER send password to client!
    """
    id: str
    email: str
    role: UserRole
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True   # allow convert SQLAlchemy model → schema


class TokenResponse(BaseModel):
    """Schema សម្រាប់ return JWT tokens ក្រោយ login ជោគជ័យ"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse
