from datetime import datetime, timedelta, timezone
from passlib.context import CryptContext
from jose import JWTError, jwt
from app.config import get_settings

settings = get_settings()

# ── Password Hashing ──────────────────────────────────────────────────
# CryptContext = "ឧបករណ៍" hash/verify password
# bcrypt = algorithm ដ៏ safe បំផុត (slow by design — harder to crack)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain_password: str) -> str:
    """
    ប្រែ plain password → hash string
    ឧ: "abc123" → "$2b$12$xK9mN..."
    """
    return pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Compare plain password ជាមួយ hash ដែល save ក្នុង DB
    return True ប្រសិនបើ ត្រូវ, False ប្រសិនបើ មិនត្រូវ
    """
    return pwd_context.verify(plain_password, hashed_password)


# ── JWT Token ─────────────────────────────────────────────────────────
def create_access_token(data: dict) -> str:
    """
    បង្កើត JWT Access Token
    - data: payload ដែល encode ចូល token (ជាធម្មតា {"sub": user_id})
    - expire: token អស់សុពលភាព ក្នុង 30 minutes
    """
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    to_encode.update({"exp": expire})

    # jwt.encode = sign token ដោយ SECRET_KEY
    # decode token ដោយគ្មាន SECRET_KEY → invalid
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_refresh_token(data: dict) -> str:
    """
    Refresh Token — អស់សុពលភាពក្នុង 7 ថ្ងៃ
    ប្រើដើម្បី renew access token ដោយមិនចាំបាច់ login ឡើងវិញ
    """
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )
    to_encode.update({"exp": expire, "type": "refresh"})

    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> dict:
    """
    Decode និង Verify JWT Token
    - return payload dict ប្រសិនបើ valid
    - raise JWTError ប្រសិនបើ invalid ឬ expired
    """
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
