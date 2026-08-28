# KaushalSetu — Production & Demo Deployment Guide (Render)

This guide provides complete instructions for deploying the **KaushalSetu** platform to [Render](https://render.com) using Infrastructure-as-Code (`render.yaml` Blueprint) or manual dashboard setup.

---

## 1. Architecture Overview

```
                            +---------------------------------+
                            |         End User Browser        |
                            +----------------+----------------+
                                             |
                     +-----------------------+-----------------------+
                     | (HTTPS Web Page)                              | (REST API Calls with JWT)
                     v                                               v
      +-----------------------------+                 +-----------------------------+
      |     Render Static Site      |                 |     Render Web Service      |
      |   (kaushalsetu-frontend)    |                 |      (kaushalsetu-api)      |
      |-----------------------------|                 |-----------------------------|
      | - React 19 + Vite SPA       |                 | - FastAPI + Python 3.11     |
      | - Pre-built static bundle   |                 | - Uvicorn on 0.0.0.0:$PORT  |
      | - SPA Rewrite (/* -> index) |                 | - CORS-enabled API          |
      +-----------------------------+                 +--------------+--------------+
                                                                     |
                                                                     | (Internal DB Connection)
                                                                     v
                                                      +-----------------------------+
                                                      |      Render PostgreSQL      |
                                                      |      (kaushalsetu-db)       |
                                                      |-----------------------------|
                                                      | - Managed relational DB     |
                                                      | - Auto-seeded demo data     |
                                                      +-----------------------------+
```

### Resource Summary

| Resource Name | Render Type | Runtime | Root Directory | Build Command | Start / Publish |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `kaushalsetu-db` | PostgreSQL | Managed DB | N/A | N/A | PostgreSQL Instance |
| `kaushalsetu-api` | Web Service | Python | `backend` | `pip install -r requirements.txt` | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| `kaushalsetu-frontend` | Static Site | Static (Node) | `.` | `npm ci && npm run build` | `dist` (with SPA rewrite) |

---

## 2. Option A: Automated 1-Click Blueprint Deployment (Recommended)

Render Blueprints allow you to deploy the database, backend API, and frontend in one click with all environment variables automatically wired.

### Step 1: Push Repository to GitHub
Ensure your latest code (including `render.yaml`) is committed and pushed to your GitHub repository:
```bash
git add render.yaml DEPLOYMENT.md
git commit -m "Add Render production deployment configuration"
git push origin main
```

### Step 2: Deploy Blueprint on Render
1. Log in to [Render Dashboard](https://dashboard.render.com).
2. Click **New +** → **Blueprint**.
3. Select and connect your **KaushalSetu** GitHub repository.
4. Render will parse `render.yaml` and display the three configured resources:
   - `kaushalsetu-db` (PostgreSQL Database)
   - `kaushalsetu-api` (Python Web Service)
   - `kaushalsetu-frontend` (Static Site)
5. Click **Apply**.
6. Render will provision the database, run the pre-deploy database seed script, launch the API, build the frontend, and deploy all services.

---

## 3. Option B: Manual Dashboard Deployment

If you prefer to configure each service manually via the Render UI:

### Step 1: Create PostgreSQL Database
1. Go to **Dashboard** → **New +** → **PostgreSQL**.
2. Settings:
   - **Name**: `kaushalsetu-db`
   - **Database**: `kaushalsetu`
   - **User**: `kaushalsetu`
   - **Plan**: `Free` (or preferred tier)
3. Click **Create Database**.
4. Once provisioned, copy the **Internal Database URL** (e.g. `postgresql://kaushalsetu:pass@dpg-xxxx-a:5432/kaushalsetu`).

### Step 2: Deploy Backend Web Service
1. Go to **Dashboard** → **New +** → **Web Service**.
2. Connect your GitHub repository.
3. Configure the service settings:
   - **Name**: `kaushalsetu-api`
   - **Region**: Same region as your database
   - **Branch**: `main`
   - **Root Directory**: `backend`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Pre-Deploy Command**: `python scripts/seed_data.py`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Health Check Path**: `/health`
4. Add **Environment Variables**:
   | Key | Value | Notes |
   | :--- | :--- | :--- |
   | `DATABASE_URL` | *Paste Internal Database URL from Step 1* | PostgreSQL connection string |
   | `JWT_SECRET` | *Click "Generate" or enter a secure random 32+ char string* | Token signing secret |
   | `JWT_ALGORITHM` | `HS256` | Algorithm |
   | `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Token lifetime |
   | `CORS_ORIGINS` | `https://kaushalsetu-frontend.onrender.com,http://localhost:5173` | Allowed frontend origins |
   | `ENVIRONMENT` | `production` | Production environment flag |
5. Click **Create Web Service**.

### Step 3: Deploy Frontend Static Site
1. Go to **Dashboard** → **New +** → **Static Site**.
2. Connect the same repository.
3. Configure the site settings:
   - **Name**: `kaushalsetu-frontend`
   - **Branch**: `main`
   - **Root Directory**: `.` (leave empty or root)
   - **Build Command**: `npm ci && npm run build`
   - **Publish Directory**: `dist`
4. Add **Environment Variable**:
   | Key | Value | Notes |
   | :--- | :--- | :--- |
   | `VITE_API_BASE_URL` | `https://kaushalsetu-api.onrender.com` | Replace with your actual backend URL |
5. Configure **Redirects / Rewrites** (under Static Site Settings):
   - **Type**: `Rewrite`
   - **Source**: `/*`
   - **Destination**: `/index.html`
6. Click **Create Static Site**.

---

## 4. Environment Variables Reference

### Backend (`kaushalsetu-api`)
| Variable | Required | Description |
| :--- | :--- | :--- |
| `DATABASE_URL` | **Yes** | SQLAlchemy connection URI (injected automatically via `fromDatabase` in Blueprint) |
| `JWT_SECRET` | **Yes** | Secret cryptographic key for encoding JWT access tokens |
| `JWT_ALGORITHM` | No | Algorithm for JWT tokens (`HS256` default) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | Expiration time for user authentication sessions (defaults to `60`) |
| `CORS_ORIGINS` | **Yes** | Comma-separated list of allowed origins. Must include the frontend's full URL (`https://...`) |
| `ENVIRONMENT` | No | `production` |
| `PORT` | Auto | Assigned dynamically by Render's container runtime |

### Frontend (`kaushalsetu-frontend`)
| Variable | Required | Description |
| :--- | :--- | :--- |
| `VITE_API_BASE_URL` | **Yes** | Full public base URL of the FastAPI backend (e.g. `https://kaushalsetu-api.onrender.com`) |

---

## 5. Database Initialization & Seeding

- **Table Creation**: Handled automatically on FastAPI application startup via `Base.metadata.create_all(bind=engine)` and inside `scripts/seed_data.py`.
- **Demo Seed Data**: Generated via `python scripts/seed_data.py`.
- **Idempotency Guarantee**:
  - The seed script checks whether records already exist (`db.query(District).first()`).
  - If records are present, it prints `"Database already seeded, skipping."` and exits with code 0.
  - This ensures that re-deployments, auto-scaling, or restarts **never duplicate data** or overwrite existing records.
- **Pre-Deploy Execution**: The script executes in Render's `preDeployCommand` lifecycle phase, ensuring the database is fully seeded and schema-ready before the new API service starts receiving traffic.

---

## 6. Verification & Health Checks

Once deployed, verify each service using these endpoints:

### 1. Backend Health Check
- **URL**: `https://<your-backend-service>.onrender.com/health`
- **Expected Response**:
  ```json
  {
    "status": "ok",
    "service": "kaushalsetu",
    "version": "1.0.0"
  }
  ```

### 2. Interactive API Documentation (Swagger)
- **URL**: `https://<your-backend-service>.onrender.com/docs`
- **Verification**: Test the `POST /api/auth/login` endpoint using demo credentials.

### 3. Frontend Application
- **URL**: `https://<your-frontend-service>.onrender.com`
- **Verification**: Ensure the login page loads cleanly without CORS or network errors in the browser console (`F12`).

---

## 7. Demo Accounts & Walkthrough Script

### Demo Credentials

| Role | Email | Password | Access Scope |
| :--- | :--- | :--- | :--- |
| **Super Admin** | `superadmin@kaushalsetu.demo` | `demo123` | Full system administration, state & district metrics |
| **State Admin** | `state.admin@kaushalsetu.demo` | `demo123` | State-level skill gap intelligence and alerts |
| **District Admin** | `district.pune@kaushalsetu.demo` | `demo123` | Pune district analytics, training centers & placements |
| **Trainer** | `trainer@kaushalsetu.demo` | `demo123` | Trainee management, attendance, employer feedback requests |
| **Employer** | `employer@kaushalsetu.demo` | `demo123` | Pending feedback requests, trainee reviews & ratings |

### 3-Minute Demonstration Script
1. **Trainer Flow**:
   - Log in as `trainer@kaushalsetu.demo` / `demo123`.
   - Open **Trainees** → Select Demo Trainee `C004821` (Pune, Data Analytics).
   - Update attendance / assessment score.
   - Click **Request Employer Feedback**.
2. **Employer Feedback Flow**:
   - Log out and log in as `employer@kaushalsetu.demo` / `demo123`.
   - View pending feedback requests on the Employer Dashboard.
   - Complete feedback with skill ratings (Technical, Job Readiness, Course Relevance).
   - Submit feedback.
3. **Intelligence & Recommendations**:
   - Log in as `state.admin@kaushalsetu.demo` / `demo123`.
   - Navigate to **Skill Gap Intelligence** → Inspect real-time radar charts and regional demand forecasts.
   - Review AI **Recommendations** & automated alerts.

---

## 8. Troubleshooting & Diagnostics

| Symptom | Probable Cause | Resolution |
| :--- | :--- | :--- |
| **Backend initial request takes ~30-50s** | Free tier spin-down after inactivity | Expected behavior on Render free tier. Subsequent requests are fast. |
| **Frontend shows "Network Error" or "CORS Error"** | `CORS_ORIGINS` mismatch in backend | Ensure `CORS_ORIGINS` on `kaushalsetu-api` contains the exact URL of `kaushalsetu-frontend` (e.g. `https://kaushalsetu-frontend.onrender.com`). |
| **Direct URL refresh gives 404 (e.g., `/login`, `/dashboard`)** | SPA rewrite rule missing on static site | Ensure static site has rewrite rule: `source: /*`, `destination: /index.html`. |
| **Backend returns 500 / "relation does not exist"** | Database seed / schema creation not run | Go to backend service in Render → **Shell** tab → run `python scripts/seed_data.py`. |
| **Frontend cannot reach API endpoints** | `VITE_API_BASE_URL` incorrect at build time | Check `VITE_API_BASE_URL` in frontend environment variables. Since Vite bakes env vars during build, trigger a **Manual Deploy → Clear build cache & deploy**. |
| **"Database already seeded, skipping" in logs** | Idempotency guard triggered | Normal and expected on subsequent deployments. Data remains preserved. |

---

## 9. Security & Production Best Practices

- **Zero Secret Exposure**: Passwords, API keys, and connection credentials are never stored in source control.
- **Dynamic Secret Generation**: `JWT_SECRET` is generated dynamically using Render's `generateValue: true` attribute.
- **Internal Database Networking**: Communication between `kaushalsetu-api` and `kaushalsetu-db` utilizes Render's private internal network.
- **HTTPS Enforcement**: Render automatically manages SSL/TLS certificates and forces HTTPS for both the web service and static site.
