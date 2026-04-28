from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from jose import JWTError
from app.database import get_db
from app.models.user import User, UserRole
from app.utils.security import decode_token

# HTTPBearer = ប្រាប់ FastAPI ថា Token ត្រូវ send ក្នុង Header:
# Authorization: Bearer <token>
bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    Dependency: ដកស្រង់ + verify JWT Token ពី request header
    ប្រើដោយ add `current_user: User = Depends(get_current_user)` ក្នុង route

    Flow:
    1. ទទួល token ពី Authorization header
    2. Decode token → ដកស្រង់ user_id
    3. ស្វែងរក user ក្នុង DB
    4. Return user object
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        # decode_token verify signature + expiry ដោយស្វ័យ
        payload = decode_token(credentials.credentials)
        user_id: str = payload.get("sub")

        if user_id is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    # ស្វែងរក user ក្នុង DB
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise credentials_exception

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled"
        )

    return user


# ── Role-based Guards ─────────────────────────────────────────────────
# ប្រើ Higher-Order Function ដើម្បីបង្កើត role checker

def require_role(*roles: UserRole):
    """
    Factory function ដែល return dependency checker សម្រាប់ specific roles

    ឧទាហរណ៍:
        @router.delete("/users/{id}")
        def delete_user(current_user = Depends(require_role(UserRole.admin))):
            ...  ← admin ប៉ុណ្ណោះ អាចចូល
    """
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required role: {[r.value for r in roles]}"
            )
        return current_user
    return role_checker


# ── Shortcut Dependencies (ងាយប្រើ) ──────────────────────────────────
# ជំនួស Depends(require_role(UserRole.admin)) → Depends(admin_only)

admin_only = require_role(UserRole.admin)
admin_or_teacher = require_role(UserRole.admin, UserRole.teacher)
admin_or_staff = require_role(UserRole.admin, UserRole.staff)
