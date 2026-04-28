import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Boolean, DateTime, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base
import enum


# Enum សម្រាប់ Role — ត្រូវ match ជាមួយ Plan
class UserRole(str, enum.Enum):
    admin = "admin"
    teacher = "teacher"
    student = "student"
    staff = "staff"


class User(Base):
    __tablename__ = "users"

    # UUID ជា Primary Key — ល្អជា Integer ព្រោះ secure + unique globally
    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )

    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    role: Mapped[UserRole] = mapped_column(
        SAEnum(UserRole), nullable=False, default=UserRole.student
    )

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # UTC time — ល្អជង LocalTime ព្រោះ server អាចនៅបរទេស
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    def __repr__(self) -> str:
        return f"<User id={self.id} email={self.email} role={self.role}>"
