# School QR Attendance System - Backend 🚀

This is the FastAPI backend for the QR Attendance System. Follow the instructions below to set up and run the project on your local machine.

## Prerequisites
Before you begin, make sure you have installed:
1. **Python** (version 3.10 or higher)
2. **PostgreSQL** (version 15 or higher)

---

## Setup Instructions

### 1. Clone the Repository
Open your terminal and run:
```bash
git clone https://github.com/Vathanak168/attendance-system-backend.git
cd attendance-system-backend
cd backend
```

### 2. Create a Virtual Environment
It is recommended to use a virtual environment to manage dependencies:
```bash
python -m venv .venv
# Activate it (Windows):
.venv\Scripts\Activate.ps1
# Activate it (Mac/Linux):
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Database & Environment Variables Setup
1. Create a database in PostgreSQL named `attendance_db`.
2. In the `backend/` folder, create a new file named **exactly** `.env`.
3. Add the following content to the `.env` file (ask the admin for the secret key if needed, or generate a new one):
```env
# Change 'postgres' to your database username if different
DATABASE_URL=postgresql://postgres@localhost:5432/attendance_db

# Secret key for JWT Token
SECRET_KEY=your_super_secret_key_123
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

### 5. Run Database Migrations
Create the necessary tables in your database by running Alembic (from the root folder `attendance-system-backend`):
```bash
cd ..
alembic upgrade head
cd backend
```

### 6. Run the Server
Start the FastAPI backend server:
```bash
uvicorn app.main:app --reload
```
The API will be running at: `http://127.0.0.1:8000`

### 7. View API Documentation
Open your browser and navigate to:
👉 **http://127.0.0.1:8000/docs** to see the Swagger UI and test the endpoints!
