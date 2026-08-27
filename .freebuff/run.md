# KaushalSetu — Full Stack Run Doc

## How to reproduce uncommitted artifacts

1. Copy `.env` from main checkout (VITE_API_BASE_URL=http://localhost:8000)
2. Ensure `node_modules` exists: `npm install` if missing
3. Backend `.env` uses SQLite by default (no PostgreSQL needed for dev)

## How to run the frontend

```bash
npm run dev
# Starts Vite on port 5173
```

## How to run the backend

```bash
cd backend
pip install -r requirements.txt
# Seed database (creates SQLite file with 10k trainees)
rm -f kaushalsetu.db
PYTHONIOENCODING=utf-8 python scripts/seed_data.py
# Start API server
PYTHONIOENCODING=utf-8 python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## Demo credentials

| Role | Email | Password |
|------|-------|----------|
| Super Admin | superadmin@kaushalsetu.demo | demo123 |
| State Admin | state.admin@kaushalsetu.demo | demo123 |
| District Admin | district.pune@kaushalsetu.demo | demo123 |
| Trainer | trainer@kaushalsetu.demo | demo123 |
| Employer | employer@kaushalsetu.demo | demo123 |

## Ports

- Frontend: 5173 (Vite)
- Backend: 8000 (FastAPI/uvicorn)
