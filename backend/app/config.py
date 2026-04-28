from pydantic_settings import BaseSettings
from functools import lru_cache
from pathlib import Path

# ── ស្វែងរក .env ដោយ absolute path ──────────────────────────────────
# __file__ = path របស់ config.py → parent.parent = backend/
# ដូច្នេះ alembic run ពី root ក៏រក .env ឃើញដែរ
ENV_FILE = Path(__file__).parent.parent / ".env"


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str

    # JWT
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # App
    APP_NAME: str = "School Attendance System"
    DEBUG: bool = False

    class Config:
        env_file = str(ENV_FILE)
        env_file_encoding = "utf-8"


# lru_cache = load ម្តងប៉ុណ្ណោះ មិន read .env file ជារឿយៗ
@lru_cache()
def get_settings() -> Settings:
    return Settings()
