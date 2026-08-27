# KaushalSetu

**"Bridging Skills to Sustainable Employment"**

AI-powered Skill-to-Employment Intelligence Platform for government skill-development programmes.

> SIH 26135 — Longitudinal employment-outcome intelligence platform that tracks trainees from enrollment through training, certification, employment, and retention.

---

## Architecture

```
React (Vite) → Axios REST API → FastAPI → Service Layer → SQLAlchemy → PostgreSQL
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 19, Vite 8, Tailwind CSS v4, Recharts |
| Backend | Python 3.11+, FastAPI, SQLAlchemy 2.x |
| Database | PostgreSQL (via Alembic migrations) |
| Auth | JWT + bcrypt password hashing |
| ML | scikit-learn (employment/retention prediction) |
| Deployment | Render (Static Site + Web Service + PostgreSQL) |

---

## Project Structure

```
kaushalsetu/
├── frontend/          (root)
│   ├── src/
│   │   ├── components/    # Reusable UI components
│   │   ├── pages/         # Page-level screens
│   │   ├── services/      # API layer (Axios)
│   │   ├── context/       # Auth context
│   │   ├── hooks/         # Reusable hooks
│   │   └── data/          # Legacy mock data
│   ├── package.json
│   └── vite.config.js
│
├── backend/
│   ├── app/
│   │   ├── core/          # Config, security, permissions
│   │   ├── database/      # Connection, base
│   │   ├── models/        # SQLAlchemy models (22+)
│   │   ├── schemas/       # Pydantic v2 schemas
│   │   ├── routers/       # API endpoints
│   │   ├── services/      # Business logic
│   │   ├── analytics/     # Metrics calculation
│   │   ├── ml/            # ML prediction models
│   │   └── utils/         # Pagination, audit
│   ├── scripts/           # Seed data generation
│   ├── tests/             # Backend tests
│   ├── requirements.txt
│   ├── Dockerfile
│   └── alembic/           # Database migrations
│
├── render.yaml        # Render deployment config
└── README.md
```

---

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 14+

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your DATABASE_URL

# Create tables and seed data
python scripts/seed_data.py

# Start the server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend Setup

```bash
cd frontend  # or root if running from root

# Install dependencies
npm install

# Configure API URL
echo "VITE_API_BASE_URL=http://localhost:8000" > .env

# Start development server
npm run dev
```

The frontend runs at `http://localhost:5173` and the backend at `http://localhost:8000`.

---

## Environment Variables

### Backend (.env)
```
DATABASE_URL=postgresql://user:password@localhost:5432/kaushalsetu
JWT_SECRET=your-secret-key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
CORS_ORIGINS=http://localhost:5173
ENVIRONMENT=development
```

### Frontend (.env)
```
VITE_API_BASE_URL=http://localhost:8000
```

---

## Demo Credentials

| Role | Email | Password |
|------|-------|----------|
| **Super Admin** | `superadmin@kaushalsetu.demo` | `demo123` |
| **State Admin** | `state.admin@kaushalsetu.demo` | `demo123` |
| **District Admin** | `district.pune@kaushalsetu.demo` | `demo123` |
| **Trainer** | `trainer@kaushalsetu.demo` | `demo123` |
| **Employer** | `employer@kaushalsetu.demo` | `demo123` |

> ⚠️ These are development/hackathon credentials only.

---

## Demo Trainee

**Trainee Code:** C004821
**District:** Pune
**Programme:** Data Analytics
**Status:** Employed
**Role:** Junior Data Analyst

| Metric | Value |
|--------|-------|
| Attendance | 91% |
| Assessment Score | 84% |
| Time to Job | 32 days |
| Technical Rating | 4/5 |
| Training Skills | Python, SQL, Excel, Power BI |
| Job Requirements | Python, SQL, Excel, Power BI, Cloud Computing |
| Skill Gap Identified | Cloud Computing (HIGH gap) |

---

## API Documentation

Once the backend is running:
- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

### Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/login` | Login and get JWT |
| GET | `/api/auth/me` | Get current user |
| GET | `/api/dashboard/state` | State-level analytics |
| GET | `/api/dashboard/district` | District analytics |
| GET | `/api/dashboard/trainer` | Trainer dashboard |
| GET | `/api/dashboard/employer` | Employer dashboard |
| GET | `/api/trainees` | List trainees (paginated) |
| GET | `/api/trainees/{id}` | Trainee detail |
| GET | `/api/trainees/{id}/timeline` | Trainee lifecycle timeline |
| GET | `/api/programmes` | List programmes |
| GET | `/api/programmes/{id}` | Programme detail |
| GET | `/api/skills/gaps` | Skill gap analysis |
| GET | `/api/skills/match` | Skill matching |
| GET | `/api/alerts` | List alerts |
| GET | `/api/alerts/recommendations` | List recommendations |
| POST | `/api/ml/predict/employment` | Employment prediction |
| POST | `/api/ml/predict/retention` | Retention prediction |
| GET | `/health` | Health check |

---

## Database

### Key Tables
- **users** — Platform users with role-based access
- **districts** — Maharashtra districts
- **organisations** — Training providers and employers
- **trainees** — Individual trainee records (anonymised)
- **programmes** — Training programmes
- **attendance** — Daily attendance records
- **assessments** — Assessment scores
- **certifications** — Certificate records
- **employment** — Employment records
- **employment_followups** — 30/90/180/365-day retention
- **employer_feedback** — Employer skill ratings
- **skills** — Canonical skill ontology
- **skill_aliases** — Skill name aliases
- **programme_skills** — Programme-skill mapping
- **labour_market_demand** — Regional skill demand
- **skill_gap_analysis** — Computed skill gaps
- **alerts** — Generated alerts
- **recommendations** — Generated recommendations
- **audit_logs** — Activity audit trail

### Migrations

```bash
cd backend
alembic revision --autogenerate -m "description"
alembic upgrade head
```

### Seed Data

```bash
cd backend
python scripts/seed_data.py
```

Generates 10,000 synthetic trainees with realistic correlations.

---

## User Roles

| Role | Access Level |
|------|-------------|
| **SUPER_ADMIN** | Full platform access, all data, user management |
| **STATE_ADMIN** | State-level analytics, programme comparison |
| **DISTRICT_ADMIN** | District-level data only |
| **TRAINER** | Assigned programmes, trainee management |
| **EMPLOYER** | Associated trainees, feedback submission |

---

## Deployment (Render)

1. Push to GitHub
2. Connect to Render
3. Deploy backend as Web Service (Docker)
4. Deploy frontend as Static Site
5. Create PostgreSQL database
6. Run seed script after deployment

```bash
# After deployment, seed the database
ssh into backend or use Render shell:
python scripts/seed_data.py
```

---

## Testing

```bash
cd backend
pytest tests/ -v
```

---

## Business Flow

```
Trainee → Training → Skills Taught → Completion → First Employment
→ Employer Feedback → Job Relevance → Retention → Skill Alignment
→ Labour Market Demand → Skill Gap → AI/Analytics → Alert
→ Recommendation → Government Action
```

---

## ⚠️ Demo Data Notice

This application uses **synthetic data** for demonstration purposes only.
All data is clearly labelled as demo data within the application.

No Aadhaar or unnecessary personal identifiers are required.

---

*Built for SIH 26135 • KaushalSetu v1.0*
