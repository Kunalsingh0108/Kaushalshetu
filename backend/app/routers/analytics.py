from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.deps import get_current_user
from app.core.permissions import UserRole
from app.database.connection import get_db
from app.models.user import User
from app.models.trainee import Trainee
from app.models.programme import Programme
from app.models.employment import Employment, EmploymentFollowup, EmployerFeedback
from app.models.district import District
from app.models.skill import SkillGapAnalysis, LabourMarketDemand

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/state")
def state_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.SUPER_ADMIN, UserRole.STATE_ADMIN]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    # Aggregate state-level metrics
    total_trainees = db.query(func.count(Trainee.id)).scalar()
    completed = db.query(func.count(Trainee.id)).filter(
        Trainee.status.in_(["COMPLETED", "CERTIFIED", "EMPLOYED"])
    ).scalar()
    employed = db.query(func.count(Trainee.id)).filter(Trainee.status == "EMPLOYED").scalar()

    # Programme comparison
    programmes = db.query(Programme).all()
    programme_analytics = []
    for p in programmes:
        p_total = db.query(func.count(Trainee.id)).filter(Trainee.programme_id == p.id).scalar()
        p_emp = db.query(func.count(Trainee.id)).filter(
            Trainee.programme_id == p.id, Trainee.status == "EMPLOYED"
        ).scalar()
        programme_analytics.append({
            "name": p.name,
            "total": p_total,
            "placement_rate": round((p_emp / p_total) * 100, 1) if p_total else 0,
        })

    # District comparison
    districts = db.query(District).all()
    district_analytics = []
    for d in districts:
        d_total = db.query(func.count(Trainee.id)).filter(Trainee.district_id == d.id).scalar()
        d_emp = db.query(func.count(Trainee.id)).filter(
            Trainee.district_id == d.id, Trainee.status == "EMPLOYED"
        ).scalar()
        district_analytics.append({
            "name": d.name,
            "total": d_total,
            "placement_rate": round((d_emp / d_total) * 100, 1) if d_total else 0,
        })

    # Top skill gaps
    gaps = db.query(SkillGapAnalysis).order_by(SkillGapAnalysis.gap_score.desc()).limit(10).all()
    top_gaps = [
        {"skill": g.skill.name if g.skill else "Unknown", "gap_score": g.gap_score, "gap_level": g.gap_level}
        for g in gaps
    ]

    # Labour market demand
    demands = db.query(LabourMarketDemand).filter(
        LabourMarketDemand.demand_level.in_(["HIGH", "CRITICAL"])
    ).limit(10).all()
    high_demand = [
        {"skill": d.skill.name if d.skill else "Unknown", "demand_level": d.demand_level, "industry": d.industry}
        for d in demands
    ]

    return {
        "total_trainees": total_trainees,
        "completion_rate": round((completed / total_trainees) * 100, 1) if total_trainees else 0,
        "placement_rate": round((employed / total_trainees) * 100, 1) if total_trainees else 0,
        "programme_analytics": programme_analytics,
        "district_analytics": district_analytics,
        "top_skill_gaps": top_gaps,
        "high_demand_skills": high_demand,
    }


@router.get("/district/{district_id}")
def district_analytics(
    district_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.SUPER_ADMIN, UserRole.STATE_ADMIN, UserRole.DISTRICT_ADMIN]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    if current_user.role == UserRole.DISTRICT_ADMIN and current_user.district_id != district_id:
        raise HTTPException(status_code=403, detail="Access denied")

    district = db.query(District).filter(District.id == district_id).first()
    if not district:
        raise HTTPException(status_code=404, detail="District not found")

    total = db.query(func.count(Trainee.id)).filter(Trainee.district_id == district_id).scalar()
    employed = db.query(func.count(Trainee.id)).filter(
        Trainee.district_id == district_id, Trainee.status == "EMPLOYED"
    ).scalar()

    return {
        "district": {"id": district.id, "name": district.name, "state": district.state},
        "total_trainees": total,
        "placement_rate": round((employed / total) * 100, 1) if total else 0,
    }


@router.get("/programmes/{programme_id}")
def programme_analytics(
    programme_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    programme = db.query(Programme).filter(Programme.id == programme_id).first()
    if not programme:
        raise HTTPException(status_code=404, detail="Programme not found")

    from app.routers.programmes import _compute_programme_analytics
    return _compute_programme_analytics(db, programme_id)
