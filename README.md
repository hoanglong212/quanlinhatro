# TroLy

Single-repo MVP scaffold with:

- FastAPI backend
- MySQL + SQLAlchemy
- React + Vite + Tailwind frontend
- JWT authentication
- Clean `backend/` and `frontend/` split

## Structure

```text
TroLy/
|-- backend/
|   |-- app/
|   |   |-- api/
|   |   |-- core/
|   |   |-- db/
|   |   |-- models/
|   |   |-- schemas/
|   |   `-- services/
|   `-- requirements.txt
|-- frontend/
|   |-- src/
|   |   |-- api/
|   |   |-- components/
|   |   |-- context/
|   |   `-- pages/
|   `-- package.json
`-- docker-compose.yml
```

## Backend core setup

1. Create a virtual environment.
2. Install dependencies from `backend/requirements.txt`.
3. Copy `backend/.env.example` to `backend/.env`.
4. Start MySQL.
5. Run the API from the `backend/` directory.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
Copy-Item backend\.env.example backend\.env
docker compose up -d
Set-Location backend
uvicorn app.main:app --reload
```

Backend endpoints:

- `GET /api/v1/health`

## Backend scaffold contents

The backend currently includes only the infrastructure layer:

- FastAPI app entrypoint and API router
- environment-driven config
- SQLAlchemy engine, session, and declarative base
- JWT/password utility helpers
- dependency aliases for future protected routes

Business modules such as rooms, contracts, readings, invoices, and owner auth routes are intentionally not implemented yet.

## Frontend setup

1. Copy `frontend/.env.example` to `frontend/.env`.
2. Install dependencies.
3. Start the Vite dev server from `frontend/`.

```powershell
Copy-Item frontend\.env.example frontend\.env
Set-Location frontend
npm.cmd install
npm.cmd run dev
```

The frontend expects the API at `http://localhost:8000/api/v1` by default and also includes a Vite proxy for `/api`.

## Notes

- This is intentionally a monolith: one backend app, one frontend app, one database.
- The JWT helpers are scaffolded now so auth routes can be added cleanly in the next phase.
- SQLAlchemy metadata is wired, but no business models are registered yet.
