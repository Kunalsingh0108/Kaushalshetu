from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.deps import get_current_user
from app.core.permissions import UserRole
from app.database.connection import get_db
from app.models.user import User
from app.models.alert import Alert, Recommendation
from app.utils.pagination import paginate
from app.utils.audit import log_action

router = APIRouter(prefix="/api/alerts", tags=["Alerts & Recommendations"])


@router.get("")
def list_alerts(
    page: int = 1,
    limit: int = 20,
    severity: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Alert)
    if severity:
        query = query.filter(Alert.severity == severity)
    query = query.order_by(Alert.created_at.desc())
    result = paginate(query, page, limit)
    result["items"] = [
        {
            "id": a.id,
            "severity": a.severity,
            "alert_type": a.alert_type,
            "title": a.title,
            "description": a.description,
            "metric_value": a.metric_value,
            "metric_label": a.metric_label,
            "programme_name": a.programme.name if a.programme else None,
            "district_name": a.district.name if a.district else None,
            "is_read": a.is_read,
            "created_at": str(a.created_at) if a.created_at else None,
        }
        for a in result["items"]
    ]
    return result


@router.get("/recommendations")
def list_recommendations(
    page: int = 1,
    limit: int = 20,
    priority: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Recommendation)
    if priority:
        query = query.filter(Recommendation.priority == priority)
    query = query.order_by(Recommendation.created_at.desc())
    result = paginate(query, page, limit)
    result["items"] = [
        {
            "id": r.id,
            "priority": r.priority,
            "title": r.title,
            "problem": r.problem,
            "evidence": r.evidence,
            "recommendation": r.recommendation,
            "impact": r.impact,
            "programme_name": r.programme.name if r.programme else None,
            "district_name": r.district.name if r.district else None,
            "skill_name": r.skill.name if r.skill else None,
            "is_read": r.is_read,
            "created_at": str(r.created_at) if r.created_at else None,
        }
        for r in result["items"]
    ]
    return result
