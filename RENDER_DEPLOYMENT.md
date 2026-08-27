# KaushalSetu — Render Deployment Guide

## Prerequisites
- GitHub account
- Render account (free tier works)
- Your code pushed to a GitHub repo

---

## STEP 1: Push to GitHub

```bash
cd "skilllink 2.0"
git init
git add .
git commit -m "KaushalSetu v1.0"

# Create repo on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/kaushalsetu.git
git push -u origin main
```

---

## STEP 2: Deploy via Render Blueprint (Easiest)

Your project already has a `render.yaml` file that defines all 3 services.

1. Go to [render.com](https://render.com) → Dashboard
2. Click **New** → **Blueprint**
3. Connect your GitHub repo
4. Render will detect `render.yaml` and create:
   - `kaushalsetu-db` (PostgreSQL database)
   - `kaushalsetu-api` (Python backend)
   - `kaushalsetu-frontend` (Static site)
5. Click **Apply** — all 3 services deploy automatically

The backend will auto-seed the database on first deploy via `preStartCommand`.

---

## STEP 3: Verify Deployment

1. **Backend:** Visit `https://kaushalsetu-api.onrender.com/health`
   Should return: `{"status": "ok", "service": "kaushalsetu"}`

2. **Frontend:** Visit `https://kaushalsetu-frontend.onrender.com`
   Should show the login page

3. **API Docs:** Visit `https://kaushalsetu-api.onrender.com/docs`
   Interactive Swagger UI for testing all endpoints

---

## STEP 4: Test the Demo Flow

| Role | Email | Password |
|------|-------|----------|
| Super Admin | superadmin@kaushalsetu.demo | demo123 |
| State Admin | state.admin@kaushalsetu.demo | demo123 |
| District Admin | district.pune@kaushalsetu.demo | demo123 |
| Trainer | trainer@kaushalsetu.demo | demo123 |
| Employer | employer@kaushalsetu.demo | demo123 |

**3-Minute Demo Script:**
1. Login as Trainer → Show 10,000+ trainees
2. Open trainee → Update attendance → Request Employer Feedback
3. Logout → Login as Employer → Show pending feedback
4. Submit feedback with ratings → "Skill gaps recalculated"
5. Navigate to Skill Gap Intelligence → Show radar chart
6. Show Recommendations → "Add Cloud Computing to curriculum"

---

## Manual Deployment (If Blueprint Doesn't Work)

### Create PostgreSQL Database
1. Render → **New** → **PostgreSQL**
2. Name: `kaushalsetu-db`
3. Copy the **Internal Database URL**

### Deploy Backend
1. Render → **New** → **Web Service**
2. Connect repo → Settings:
   - **Root Directory:** `backend`
   - **Build:** `pip install -r requirements.txt`
   - **Start:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
3. Environment Variables:

| Key | Value |
|-----|-------|
| DATABASE_URL | *(paste from Step 2)* |
| JWT_SECRET | *(Render auto-generates)* |
| JWT_ALGORITHM | HS256 |
| ACCESS_TOKEN_EXPIRE_MINUTES | 60 |
| CORS_ORIGINS | https://kaushalsetu-frontend.onrender.com |
| ENVIRONMENT | production |

### Seed Database
After backend deploys, go to **Shell** tab and run:
```bash
python scripts/seed_data.py
```

### Deploy Frontend
1. Render → **New** → **Static Site**
2. Connect same repo:
   - **Root Directory:** `.` (leave empty)
   - **Build:** `npm install && npm run build`
   - **Publish Directory:** `dist`
3. Environment Variable:
   - `VITE_API_BASE_URL` = `https://kaushalsetu-api.onrender.com`

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Backend won't start | Check DATABASE_URL is set correctly |
| Frontend can't reach API | Check VITE_API_BASE_URL env var |
| CORS error in browser | Update CORS_ORIGINS to frontend URL |
| "Table doesn't exist" | Run seed script in backend Shell tab |
| Cold start slow (30s+) | Free tier cold starts are normal |
| 502 Bad Gateway | Backend starting up, wait 60s and retry |
| "Already seeded" message | Normal — idempotent, safe to restart |

---

## Environment Variables Reference

### Backend (.env)
```
DATABASE_URL=postgresql://user:pass@host:5432/dbname
JWT_SECRET=your-production-secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
CORS_ORIGINS=https://kaushalsetu-frontend.onrender.com
ENVIRONMENT=production
```

### Frontend
```
VITE_API_BASE_URL=https://kaushalsetu-api.onrender.com
```
