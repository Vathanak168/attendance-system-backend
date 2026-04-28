from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.database import engine, Base
from app.models import User  # noqa: F401
from app.routers import auth, classes, students, teachers, staff, attendance, reports  # ← import routers

settings = get_settings()


# lifespan = code ដែល run ពេល server start និង stop
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Server Start
    print(f"[START] {settings.APP_NAME} is starting...")
    yield
    # Server Stop
    print("[STOP] Server shutting down...")


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="QR-based Attendance Management System for Schools",
    debug=settings.DEBUG,
    lifespan=lifespan,
)

# CORS — អនុញ្ញាតឲ្យ React Frontend (Vite port 5173) call API បាន
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check — test ថា server ដំណើរការ
@app.get("/", tags=["Health"])
def root():
    return {
        "app": settings.APP_NAME,
        "status": "running",
        "version": "1.0.0",
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}


# ── Routers ───────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(classes.router)
app.include_router(students.router)
app.include_router(teachers.router) 
app.include_router(staff.router)    
app.include_router(attendance.router)
app.include_router(reports.router) # ← Register endpoint សម្រាប់ Reports
