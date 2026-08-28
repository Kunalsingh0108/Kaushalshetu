from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.database.base import Base
from app.database.connection import engine
from scripts.seed_data import create_data

# Import all models to ensure they are registered
import app.models  # noqa: F401

app = FastAPI(
    title="KaushalSetu API",
    description="AI-powered Skill-to-Employment Intelligence Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "kaushalsetu", "version": "1.0.0"}


# Register routers
from app.routers import auth, dashboard, trainees, programmes, employment, skills, analytics, alerts, ml, trainer, employer  # noqa: F401

app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(trainees.router)
app.include_router(programmes.router)
app.include_router(employment.router)
app.include_router(skills.router)
app.include_router(analytics.router)
app.include_router(alerts.router)
app.include_router(ml.router)
app.include_router(trainer.router)
app.include_router(employer.router)


# Create tables and auto-seed demo data if empty
@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    create_data()


# Notifications endpoint
from app.core.deps import get_current_user
from app.core.permissions import UserRole
from app.models.feedback_request import Notification as NotificationModel
from sqlalchemy.orm import Session
from app.database.connection import get_db
from sqlalchemy import func


@app.get("/api/notifications")
def get_notifications(
    limit: int = 20,
    unread_only: bool = False,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    query = db.query(NotificationModel).filter(NotificationModel.user_id == current_user.id)
    if unread_only:
        query = query.filter(NotificationModel.is_read == 0)
    notifications = query.order_by(NotificationModel.created_at.desc()).limit(limit).all()
    unread_count = db.query(func.count(NotificationModel.id)).filter(
        NotificationModel.user_id == current_user.id,
        NotificationModel.is_read == 0
    ).scalar()
    return {
        "items": [
            {
                "id": n.id,
                "type": n.type,
                "title": n.title,
                "message": n.message,
                "reference_id": n.reference_id,
                "reference_type": n.reference_type,
                "is_read": n.is_read,
                "created_at": str(n.created_at) if n.created_at else None,
            }
            for n in notifications
        ],
        "unread_count": unread_count,
    }


@app.patch("/api/notifications/{notification_id}/read")
def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    n = db.query(NotificationModel).filter(
        NotificationModel.id == notification_id,
        NotificationModel.user_id == current_user.id
    ).first()
    if not n:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Notification not found")
    n.is_read = 1
    db.commit()
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
