from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.user import User, UserRole
from app.schemas.user import UserCreate, LoginRequest, TokenResponse, UserResponse
from app.utils.security import hash_password, verify_password, create_access_token, create_refresh_token


def register_user(db: Session, data: UserCreate) -> User:
    """
    Register user ថ្មី
    1. Check ថា email មានរួចហើយឬទេ
    2. Hash password
    3. Save to DB
    """
    # Check duplicate email
    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Hash password — NEVER save plain text password
    new_user = User(
        email=data.email,
        password_hash=hash_password(data.password),
        role=data.role,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)   # reload from DB ដើម្បីបាន id + timestamps
    return new_user


def login_user(db: Session, data: LoginRequest) -> TokenResponse:
    """
    Login logic:
    1. ស្វែងរក user ដោយ email
    2. Verify password
    3. Create JWT tokens
    4. Return tokens + user info
    """
    # ស្វែងរក user
    user = db.query(User).filter(User.email == data.email).first()

    # ⚠️ ប្រើ message ដូចគ្នា (ចៀសវាង user enumeration attack)
    INVALID_MSG = "Invalid email or password"

    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=INVALID_MSG)

    if not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=INVALID_MSG)

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is disabled")

    # Create JWT tokens
    payload = {"sub": user.id, "role": user.role.value}
    access_token = create_access_token(payload)
    refresh_token = create_refresh_token(payload)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=UserResponse.model_validate(user),
    )
