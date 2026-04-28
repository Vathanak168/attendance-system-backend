from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.user import UserCreate, LoginRequest, TokenResponse, UserResponse
from app.services import auth_service
from app.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=201)
def register(data: UserCreate, db: Session = Depends(get_db)):
    """
    Register user ថ្មី

    - **email**: valid email format
    - **password**: minimum 8 characters
    - **role**: admin | teacher | student | staff
    """
    return auth_service.register_user(db, data)


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    """
    Login ហើយទទួល JWT tokens

    Returns:
    - **access_token**: ប្រើសម្រាប់ call protected APIs (valid 30 min)
    - **refresh_token**: ប្រើ renew access token (valid 7 days)
    - **user**: user info
    """
    return auth_service.login_user(db, data)


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """
    ទទួល profile របស់ user ដែល login ស្រាប់

    ⚠️ Protected route — ត្រូវ send Token ក្នុង Header:
    Authorization: Bearer <your_token>
    """
    return current_user

