# Render Deployment Analysis: KaushalSetu Platform

This document presents a comprehensive technical audit of the KaushalSetu repository to prepare for seamless deployment on Render.

---

## 1. Executive Summary & Technology Stack

| Component | Technology | Version / Details |
| :--- | :--- | :--- |
| **Frontend Framework** | React 19 + Vite + React Router v7 | `react@^19.2.8`, `vite@^8.2.2`, `react-router-dom@^7.18.2`, Tailwind CSS v4 |
| **Backend Framework** | FastAPI (Python ASGI) | `fastapi==0.115.0`, `uvicorn[standard]==0.30.6`, `pydantic==2.9.2` |
| **Database & ORM** | PostgreSQL + SQLAlchemy 2.0 | `psycopg2-binary==2.9.9`, `sqlalchemy==2.0.35` (SQLite fallback for dev) |
| **Authentication** | JWT (Jose + Passlib Bcrypt) | `python-jose[cryptography]==3.3.0`, `passlib[bcrypt]==1.7.4` |
| **Architecture** | Decoupled Client-Server | Static Frontend SPA + RESTful API Web Service + Managed PostgreSQL |

---

## 2. Detailed Checklist & Audit Findings (Questions 1 – 15)

### 1. Frontend Framework
- **Framework**: React 19 (`react: ^19.2.8`, `react-dom: ^19.2.8`)
- **Build Tool**: Vite 8 (`vite: ^8.2.2`, `@vitejs/plugin-react: ^6.1.0`)
- **Routing**: React Router v7 (`react-router-dom: ^7.18.2`)
- **Styling & UI**: Tailwind CSS v4 (`@tailwindcss/vite: ^4.3.3`, `tailwindcss: ^4.3.3`), Lucide React icons (`lucide-react: ^1.34.0`), Recharts (`recharts: ^3.10.1`), Framer Motion (`framer-motion: ^13.1.1`)

### 2. Backend Framework
- **Framework**: FastAPI (`fastapi==0.115.0`)
- **ASGI Server**: Uvicorn (`uvicorn[standard]==0.30.6`)
- **Validation & Settings**: Pydantic v2 & Pydantic Settings (`pydantic==2.9.2`, `pydantic-settings==2.5.2`)
- **HTTP Client / Utilities**: `httpx==0.27.2`, `python-multipart==0.0.12`

### 3. Database
- **Production Database**: PostgreSQL (Render Managed PostgreSQL database).
- **ORM / Driver**: SQLAlchemy 2.0 (`sqlalchemy==2.0.35`) and `psycopg2-binary==2.9.9`.
- **Local Dev Fallback**: SQLite (`sqlite:///kaushalsetu.db`).

### 4. Frontend Build Command
- **Command**: `npm install && npm run build` (or `npm run build`)
- **Output / Publish Directory**: `dist`
- **Behavior**: Executes `vite build`, bundling static assets (HTML, CSS, JS) into `dist/`.

### 5. Backend Build / Install Command
- **Command**: `pip install -r requirements.txt`
- **Root Directory**: `backend` (or if run from root: `pip install -r backend/requirements.txt`)
- **Python Version**: Python 3.11+

### 6. Backend Start Command
- **Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- **Pre-Start / Initial Seed Command**: `python scripts/seed_data.py` (via Render `preStartCommand` or chained via `python scripts/seed_data.py && uvicorn app.main:app --host 0.0.0.0 --port $PORT`)

### 7. Frontend Start / Serve Command
- **Render Static Site (Recommended)**: No start command required. Render automatically serves the generated assets from the `dist` publish directory via global CDN.
- **Render Web Service (Alternative)**: `npx serve dist -s -p $PORT` or `npm run preview -- --host 0.0.0.0 --port $PORT`.

### 8. Required Environment Variables

#### Backend Web Service
| Variable Name | Required | Default / Example Value | Description |
| :--- | :--- | :--- | :--- |
| `DATABASE_URL` | **Yes** | `postgresql://user:pass@host:5432/dbname` | Full connection string to PostgreSQL (Internal DB URL on Render) |
| `JWT_SECRET` | **Yes** | `generate-a-secure-random-secret-key` | Secret key for signing authentication JWT tokens |
| `JWT_ALGORITHM` | No | `HS256` | JWT signing algorithm (defaults to `HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | `60` | Token expiration duration in minutes |
| `CORS_ORIGINS` | **Yes** | `https://kaushalsetu-frontend.onrender.com` | Comma-separated list of allowed frontend origins |
| `ENVIRONMENT` | No | `production` | Environment mode (`production` or `development`) |
| `PORT` | Auto | Assigned by Render (e.g. `10000`) | Port to bind the HTTP server |

#### Frontend Static Site
| Variable Name | Required | Example Value | Description |
| :--- | :--- | :--- | :--- |
| `VITE_API_BASE_URL` | **Yes** | `https://kaushalsetu-api.onrender.com` | Public URL of the deployed backend API |

### 9. API Base URL Configuration
- Located in `src/services/api.js` (line 3):
  ```javascript
  const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
  ```
- Reads the Vite environment variable `VITE_API_BASE_URL` at build time.
- All frontend API calls route through this base instance (`/api/auth`, `/api/trainees`, `/api/dashboard`, `/api/analytics`, etc.).

### 10. Database Connection Configuration
- Defined in `backend/app/core/config.py` using `pydantic-settings`:
  ```python
  class Settings(BaseSettings):
      DATABASE_URL: str = "sqlite:///kaushalsetu.db"
  ```
- Instantiated in `backend/app/database/connection.py`:
  ```python
  connect_args = {}
  if settings.DATABASE_URL.startswith("sqlite"):
      connect_args["check_same_thread"] = False

  engine = create_engine(
      settings.DATABASE_URL,
      pool_pre_ping=True,
      connect_args=connect_args,
  )
  ```
- Supports PostgreSQL connection strings directly via `psycopg2-binary`.

### 11. Separate Render Services Requirement
- **Yes**. Frontend and backend should be deployed as separate Render services:
  1. **Database**: Render PostgreSQL Managed Instance (`kaushalsetu-db`).
  2. **Backend**: Render Web Service (`kaushalsetu-api`, Python runtime).
  3. **Frontend**: Render Static Site (`kaushalsetu-frontend`, Node build -> CDN static hosting).

### 12. Whether Docker is Required
- **No**. Docker is **not required**.
  - Render provides first-class native support for Python Web Services and Node.js Static Sites.
  - Native deployment provides faster build times, automatic caching, and minimal maintenance overhead.
  - (A standard `backend/Dockerfile` is present in the repository as an alternative container option, but native build is recommended on Render).

### 13. CORS Configuration
- **Yes**, CORS requires configuration.
- In `backend/app/main.py`:
  ```python
  app.add_middleware(
      CORSMiddleware,
      allow_origins=settings.cors_origins_list,
      allow_credentials=True,
      allow_methods=["*"],
      allow_headers=["*"],
  )
  ```
- `settings.cors_origins_list` parses comma-separated origins from `CORS_ORIGINS`.
- **Action Needed**: Set `CORS_ORIGINS` on the backend service to include the frontend URL (e.g. `https://kaushalsetu-frontend.onrender.com`).

### 14. Backend Binding (0.0.0.0 and PORT)
- **Status**: The backend code is ready to bind dynamically.
- The Uvicorn start command must explicitly specify `--host 0.0.0.0 --port $PORT`:
  ```bash
  uvicorn app.main:app --host 0.0.0.0 --port $PORT
  ```
- In `backend/app/main.py`, default reload execution specifies `0.0.0.0:8000`. Using the CLI command on Render will correctly utilize Render's dynamic `$PORT`.

### 15. Migrations & Seed Scripts
- **Table Creation**: `Base.metadata.create_all(bind=engine)` runs on FastAPI startup (`@app.on_event("startup")` in `backend/app/main.py`) and is also included in `seed_data.py`.
- **Data Seeding**: `backend/scripts/seed_data.py` generates the required demo dataset (districts, programmes, skills, demo users, trainees, feedback, alerts).
- **Idempotency**: `backend/scripts/seed_data.py` is **safe and idempotent** on PostgreSQL. It checks `db.query(District).first()` and automatically skips seeding if data already exists, preventing duplicate records on re-deployments.
- **Alembic**: Alembic is initialized in `backend/alembic.ini` and `backend/alembic/env.py`, but does not have pre-generated migration files in `alembic/versions/`. Therefore, `Base.metadata.create_all` + `seed_data.py` is the primary and sufficient initialization mechanism.

---

## 3. Render Deployment Architecture Diagram

```
                       +-------------------------------+
                       |         User Browser          |
                       +---------------+---------------+
                                       |
                   +-------------------+-------------------+
                   | (HTTPS Request)                       | (API Calls with JWT)
                   v                                       v
     +---------------------------+           +---------------------------+
     |   Render Static Site      |           |    Render Web Service     |
     |  (kaushalsetu-frontend)   |           |     (kaushalsetu-api)     |
     |---------------------------|           |---------------------------|
     | - React 19 + Vite SPA     |           | - FastAPI + Uvicorn       |
     | - Dist directory CDN      |           | - Port $PORT, 0.0.0.0     |
     | - Rewrite rule (/*)       |           | - CORS Origins whitelist  |
     +---------------------------+           +-------------+-------------+
                                                           |
                                                           | (Internal DB Network)
                                                           v
                                             +---------------------------+
                                             |    Render PostgreSQL      |
                                             |     (kaushalsetu-db)      |
                                             |---------------------------|
                                             | - Persistent Storage      |
                                             | - Seeded Demo Data        |
                                             +---------------------------+
```

---

## 4. Key Deployment Considerations & Best Practices

1. **SPA Client-Side Routing Rewrite Rule**:
   - Because React Router uses client-side routing, any direct navigation or page refresh (e.g. `/login`, `/dashboard`, `/trainees`) must route to `/index.html`.
   - On Render Static Sites, configure a rewrite rule:
     - **Type**: Rewrite
     - **Source**: `/*`
     - **Destination**: `/index.html`

2. **Blueprint Automation (`render.yaml`)**:
   - A `render.yaml` infrastructure-as-code specification file in the root repository allows 1-click deployment of all 3 services (Database, API, Frontend) with environment variable wiring.

3. **Database Pre-Start Command**:
   - Utilizing `preStartCommand: "python scripts/seed_data.py"` on Render ensures database tables and demo seed data are initialized prior to the API accepting web traffic.
