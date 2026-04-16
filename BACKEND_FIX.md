# Backend Not Running - Issue & Solution

## Problem Analysis

The backend wasn't running on the website due to **infrastructure configuration issues**:

### Root Causes:
1. **Database connection URL hardcoded to localhost** - The `.env` file had `DATABASE_URL=mysql+pymysql://troly:troly@127.0.0.1:3306/troly_db`, which only works if MySQL is running natively on your machine
2. **Backend not containerized** - The `docker-compose.yml` only included the MySQL service, not the FastAPI backend
3. **No health check for MySQL** - Docker Compose wasn't waiting for MySQL to be ready before the backend tried to connect

## Solution Implemented

### 1. Updated `backend/.env.example`
- Added a comment explaining the DATABASE_URL configuration
- Users can now see they should use `127.0.0.1` for local MySQL or `mysql` when running via Docker Compose

### 2. Updated `docker-compose.yml`
- **Added backend service**: Now runs the FastAPI backend in a container
- **Added MySQL health check**: Ensures the database is ready before the backend connects
- **Service networking**: Backend can now reach MySQL using the service name `mysql` instead of `127.0.0.1`
- **Volume mounts**: Code changes are reflected in real-time (development mode)

### 3. Created `backend/Dockerfile`
- Multi-stage build for the Python backend
- Installs dependencies from `requirements.txt`
- Exposes port 8000
- Runs uvicorn with proper host/port configuration

## How to Run

### Option 1: Local MySQL + Python Venv (Development)
```powershell
# Start MySQL only
docker compose up -d mysql

# In backend/ directory
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Option 2: Full Docker Compose (Recommended)
```powershell
# Builds and runs both MySQL and FastAPI backend
docker compose up --build
```

The backend will be available at `http://localhost:8000`
Health check endpoint: `GET http://localhost:8000/api/v1/health`

## Verification

1. Backend is running: Check the console output shows "Uvicorn running on http://0.0.0.0:8000"
2. Database is connected: The `/api/v1/health` endpoint returns `{"status": "ok"}`
3. Frontend can reach backend: Frontend at `http://localhost:5173` can make requests to `http://localhost:8000/api/v1/*`
