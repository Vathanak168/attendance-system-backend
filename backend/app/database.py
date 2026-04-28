from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.config import get_settings

settings = get_settings()

# Engine = ការភ្ជាប់ជាមួយ PostgreSQL
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,  # True = print SQL queries (debug mode)
)

# SessionLocal = factory ដែល create database session per request
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


# Base class ដែល models ទាំងអស់ inherit ពី
class Base(DeclarativeBase):
    pass


# Dependency: FastAPI ប្រើ function នេះ inject db session ចូល routes
def get_db():
    db = SessionLocal()
    try:
        yield db       # ផ្តល់ session ទៅ route
    finally:
        db.close()     # close session ទោះបីមាន error ក៏ close ដែរ
