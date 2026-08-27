from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.deps import get_current_user
from app.core.permissions import UserRole
from app.database.connection import get_db
from app.models.user import User
from app.models.programme import Programme
from app.models.trainee import Trainee
from app.models.employment import Employment, EmploymentFollowup, EmployerFeedback
from app.models.skill import ProgrammeSkill, SkillGapAnalysis
from app.utils.pagination import paginate

router = APIRouter(prefix="/api/programmes", tags=["Programmes"])


def _compute_programme_analytics(db: Session, programme_id: int):
    total = db.query(func.count(Trainee.id)).filter(Trainee.programme_id == programme_id).scalar()
    completed = db.query(func.count(Trainee.id)).filter(
        Trainee.programme_id == programme_id,
        Trainee.status.in_(["COMPLETED", "CERTIFIED", "EMPLOYED"])
    ).scalar()
    certified = db.query(func.count(Trainee.id)).filter(
        Trainee.programme_id == programme_id,
        Trainee.status.in_(["CERTIFIED", "EMPLOYED"])
    ).scalar()
    employed = db.query(func.count(Trainee.id)).filter(
        Trainee.programme_id == programme_id,
        Trainee.status == "EMPLOYED"
    ).scalar()

    completion_rate = round((completed / total) * 100, 1) if total else 0
    certification_rate = round((certified / total) * 100, 1) if total else 0
    placement_rate = round((employed / total) * 100, 1) if total else 0

    # Time to job
    times = db.query(
        func.extract('epoch', Employment.joining_date - Trainee.training_end_date) / 86400
    ).join(Trainee, Trainee.id == Employment.trainee_id).filter(
        Trainee.programme_id == programme_id,
        Employment.joining_date.isnot(None),
        Trainee.training_end_date.isnot(None),
        Employment.verification_status == "VERIFIED",
    ).all()
    times = [t[0] for t in times if t[0] is not None and t[0] >= 0]
    times.sort()
    median_time = 0
    if times:
        n = len(times)
        median_time = (times[n//2 - 1] + times[n//2]) / 2 if n % 2 == 0 else times[n//2]

    # Retention
    retention = {}
    for ft in ["30DAY", "90DAY", "180DAY", "365DAY"]:
        followups = db.query(EmploymentFollowup).join(Trainee).filter(
            Trainee.programme_id == programme_id,
            EmploymentFollowup.followup_type == ft,
        ).all()
        if followups:
            retained = sum(1 for f in followups if f.is_retained == 1)
            retention[ft] = round((retained / len(followups)) * 100, 1)
        else:
            retention[ft] = 0

    # Job relevance (from employer feedback)
    feedbacks = db.query(EmployerFeedback).join(Trainee).filter(
        Trainee.programme_id == programme_id,
        EmployerFeedback.training_relevance.isnot(None),
    ).all()
    avg_relevance = 0
    if feedbacks:
        avg_relevance = round(sum(f.training_relevance for f in feedbacks) / len(feedbacks), 1)

    # Skill alignment
    programme_skills = db.query(ProgrammeSkill).filter(ProgrammeSkill.programme_id == programme_id).all()
    skill_names = [ps.skill.name for ps in programme_skills if ps.skill]
    coverage_scores = [ps.coverage_score for ps in programme_skills if ps.coverage_score]
    avg_skill_alignment = round(sum(coverage_scores) / len(coverage_scores), 1) if coverage_scores else 0

    # Skill gaps
    skill_gaps = db.query(SkillGapAnalysis).filter(SkillGapAnalysis.programme_id == programme_id).all()
    gaps = []
    for sg in skill_gaps:
        gaps.append({
            "skill": sg.skill.name if sg.skill else "Unknown",
            "training_coverage": sg.training_coverage,
            "job_demand": sg.job_demand,
            "market_demand": sg.market_demand,
            "gap_score": sg.gap_score,
            "gap_level": sg.gap_level,
        })

    return {
        "total_trainees": total,
        "completion_rate": completion_rate,
        "certification_rate": certification_rate,
        "placement_rate": placement_rate,
        "median_time_to_job": median_time,
        "retention_30_day": retention.get("30DAY", 0),
        "retention_90_day": retention.get("90DAY", 0),
        "retention_180_day": retention.get("180DAY", 0),
        "retention_365_day": retention.get("365DAY", 0),
        "job_relevance": avg_relevance,
        "skill_alignment": avg_skill_alignment,
        "programme_skills": skill_names,
        "skill_gaps": gaps,
    }


@router.get("")
def list_programmes(
    page: int = 1,
    limit: int = 20,
    district_id: int | None = None,
    sector: str | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Programme)
    if sector:
        query = query.filter(Programme.sector == sector)
    if search:
        query = query.filter(Programme.name.ilike(f"%{search}%"))
    query = query.order_by(Programme.name)
    result = paginate(query, page, limit)

    items = []
    for p in result["items"]:
        analytics = _compute_programme_analytics(db, p.id)
        items.append({
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "sector": p.sector,
            "provider_name": p.provider.name if p.provider else None,
            "provider_id": p.provider_id,
            "duration_weeks": p.duration_weeks,
            "analytics": analytics,
        })
    result["items"] = items
    return result


@router.get("/{programme_id}")
def get_programme(
    programme_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    programme = db.query(Programme).filter(Programme.id == programme_id).first()
    if not programme:
        raise HTTPException(status_code=404, detail="Programme not found")

    analytics = _compute_programme_analytics(db, programme_id)

    return {
        "id": programme.id,
        "name": programme.name,
        "description": programme.description,
        "sector": programme.sector,
        "provider_name": programme.provider.name if programme.provider else None,
        "provider_id": programme.provider_id,
        "duration_weeks": programme.duration_weeks,
        "analytics": analytics,
        "is_demo": True,
    }


@router.get("/{programme_id}/analytics")
def get_programme_analytics(
    programme_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    programme = db.query(Programme).filter(Programme.id == programme_id).first()
    if not programme:
        raise HTTPException(status_code=404, detail="Programme not found")

    return _compute_programme_analytics(db, programme_id)
