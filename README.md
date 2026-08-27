# KaushalSetu

**Bridging Skills to Sustainable Employment**

KaushalSetu is a longitudinal skill-to-employment intelligence platform built for government skill-development programmes. It answers one core question: *What happened to the people we trained?*

The platform follows a trainee from enrolment through training, certification, first employment, and up to 365-day retention — combining training data, employer feedback, skill alignment, and labour-market demand to surface actionable insights for government stakeholders.

> **Smart India Hackathon 26135** — Team project

---

## What It Does

- **Tracks** trainees across their entire journey — from classroom to career
- **Connects** trainers with employers through a structured feedback system
- **Analyses** skill gaps by comparing training content with real job requirements
- **Predicts** employment and retention outcomes using data-driven models
- **Recommends** curriculum improvements based on employer feedback and market demand

The platform serves four user roles — State Admin, District Admin, Trainer, and Employer — each with a tailored dashboard showing only what they need.

---

## How It Works

```
Trainer adds trainee → Trainee completes training → Gets employed
→ Trainer requests employer feedback → Employer rates skills and training
→ Skill Gap Engine recalculates → Alerts and recommendations generated
→ State/District dashboards update with new intelligence
```

Everything flows through the backend. The trainer never directly contacts the employer — the system mediates the entire feedback loop.

---

## Tech Stack

| Layer | What |
|-------|------|
| Frontend | React 19, Vite 8, Tailwind CSS, Recharts |
| Backend | FastAPI, SQLAlchemy, Pydantic |
| Database | PostgreSQL (SQLite for local dev) |
| Auth | JWT tokens with bcrypt password hashing |
| ML Layer | Heuristic employment and retention predictions |
| Deploy | Render (static site + web service + managed DB) |

---

## Getting Started

### What You Need

- Python 3.11 or higher
- Node.js 18 or higher
- PostgreSQL 14+ (or just use SQLite for local development)

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv/Scripts/activate
pip install -r requirements.txt
cp .env.example .env
python scripts/seed_data.py
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The API runs at `http://localhost:8000`. Explore all endpoints at `http://localhost:8000/docs`.

### Frontend

From the project root:

```bash
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## Demo Accounts

All passwords are `demo123`:

| Role | Email |
|------|-------|
| Super Admin | `superadmin@kaushalsetu.demo` |
| State Admin | `state.admin@kaushalsetu.demo` |
| District Admin | `district.pune@kaushalsetu.demo` |
| Trainer | `trainer@kaushalsetu.demo` |
| Employer | `employer@kaushalsetu.demo` |

---

## Project Structure

```
.
├── src/                    # React frontend
│   ├── components/         # Shared UI components
│   ├── pages/              # Page-level views
│   ├── services/           # API client (Axios)
│   ├── context/            # Auth context and role routing
│   └── hooks/              # Custom React hooks
│
├── backend/
│   ├── app/
│   │   ├── core/           # Config, auth, permissions
│   │   ├── database/       # SQLAlchemy engine and session
│   │   ├── models/         # Database models
│   │   ├── schemas/        # Pydantic request/response schemas
│   │   ├── routers/        # API endpoint definitions
│   │   ├── services/       # Business logic and intelligence engines
│   │   ├── analytics/      # Metrics calculation
│   │   └── ml/             # Employment and retention predictions
│   ├── scripts/            # Database seeding
│   ├── tests/              # API tests
│   ├── requirements.txt
│   └── Dockerfile
│
├── render.yaml             # One-click Render deployment
└── README.md
```

---

## Key Features

### Role-Based Dashboards

Each user sees a dashboard tailored to their role:

- **State Admin** — State-wide KPIs, district comparisons, programme rankings, skill gap map
- **District Admin** — District-specific metrics, local programme performance, provider comparisons
- **Trainer** — Assigned trainees, training progress, feedback request management
- **Employer** — Pending feedback requests, trainee evaluations, course ratings

### Trainer → Employer Feedback Loop

This is the core intelligence flow:

1. Trainer opens a trainee profile
2. Clicks "Request Employer Feedback" and selects the feedback type (30-day, 90-day, etc.)
3. The system creates a notification for the employer
4. Employer logs in, sees the request, and submits detailed ratings
5. The Skill Gap Engine automatically recalculates skill gaps
6. Alerts and recommendations regenerate based on the new data
7. Government dashboards reflect the updated intelligence

### Skill Gap Intelligence

The engine compares four signals for every skill:

- **Training coverage** — Does the programme teach this skill?
- **Job requirements** — Do employers need this skill?
- **Employer feedback** — Are trainees missing this skill on the job?
- **Labour-market demand** — Is there market demand for this skill?

Skills with high gaps are flagged as priority for curriculum improvement.

### ML Predictions

- **Employment Prediction** — Probability of a trainee finding a job, based on programme performance and individual metrics
- **Retention Prediction** — Likelihood of a trainee staying employed at 180 days

Both are labelled as predictions, not guarantees.

---

## API Endpoints

The backend exposes a REST API with full Swagger documentation at `/docs`.

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/login` | Authenticate and get a JWT |
| GET | `/api/dashboard/state` | State-level analytics dashboard |
| GET | `/api/dashboard/district` | District-level dashboard |
| GET | `/api/dashboard/trainer` | Trainer dashboard |
| GET | `/api/dashboard/employer` | Employer dashboard |
| GET | `/api/trainees` | List trainees with pagination |
| GET | `/api/trainees/{id}` | Trainee detail and timeline |
| POST | `/api/trainer/trainees` | Add a new trainee |
| POST | `/api/trainer/feedback-requests` | Request employer feedback |
| GET | `/api/employer/feedback-requests` | View pending feedback |
| POST | `/api/employer/feedback` | Submit feedback ratings |
| GET | `/api/programmes` | List programmes |
| GET | `/api/skills/gaps` | Skill gap analysis |
| GET | `/api/alerts` | System-generated alerts |
| GET | `/api/alerts/recommendations` | Actionable recommendations |
| POST | `/api/ml/predict/employment` | Employment prediction |
| POST | `/api/ml/predict/retention` | Retention prediction |
| GET | `/api/notifications` | In-app notifications |
| GET | `/health` | Health check |

---

## Deployment

The project includes a `render.yaml` blueprint for one-click deployment on Render.

1. Push this repo to GitHub
2. On Render, click **New** → **Blueprint**
3. Connect your GitHub repo
4. Render detects `render.yaml` and provisions all three services:
   - PostgreSQL database (managed)
   - Backend API (Python web service)
   - Frontend (static site)
5. The backend auto-seeds the database on first deploy

For detailed instructions, see [RENDER_DEPLOYMENT.md](RENDER_DEPLOYMENT.md).

---

## Testing

```bash
cd backend
pytest tests/ -v
```

---

## A Note on Data

This application uses **synthetic data** generated for demonstration purposes. The 10,000 trainee records are algorithmically generated with realistic correlations — higher attendance leads to higher completion probability, better skill alignment leads to better employment outcomes, and so on.

No real personal data, Aadhaar numbers, or bank account information is used or required.

---

*Built for Smart India Hackathon 26135*
