from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.deps import get_current_user
from app.core.permissions import UserRole
from app.database.connection import get_db
from app.models.user import User
from app.models.trainee import Trainee
from app.models.programme import Programme
from app.models.organisation import Organisation
from app.models.employment import Employment, EmploymentFollowup
from app.models.training import Attendance, Assessment, Certification
from app.models.skill import SkillGapAnalysis
from app.models.alert import Alert, Recommendation
from app.models.district import District
from app.models.feedback_request import FeedbackRequest, Notification
from app.services.analytics_service import get_state_feedback_insights

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


def _compute_time_to_job(db: Session, district_id: int | None = None):
    """Compute median time to first job from employment + trainee data."""
    query = db.query(
        func.extract('epoch', Employment.joining_date - Trainee.training_end_date) / 86400
    ).join(Trainee, Trainee.id == Employment.trainee_id).filter(
        Employment.joining_date.isnot(None),
        Trainee.training_end_date.isnot(None),
        Employment.verification_status == "VERIFIED",
    )
    if district_id:
        query = query.filter(Trainee.district_id == district_id)
    times = [r[0] for r in query.all() if r[0] is not None and r[0] >= 0]
    if not times:
        return 0
    times.sort()
    n = len(times)
    if n % 2 == 0:
        return (times[n // 2 - 1] + times[n // 2]) / 2
    return times[n // 2]


def _compute_retention(db: Session, followup_type: str, district_id: int | None = None):
    """Compute retention rate for a given followup type."""
    query = db.query(EmploymentFollowup).filter(
        EmploymentFollowup.followup_type == followup_type
    )
    if district_id:
        query = query.join(Trainee, Trainee.id == EmploymentFollowup.trainee_id).filter(
            Trainee.district_id == district_id
        )
    followups = query.all()
    if not followups:
        return 0
    retained = sum(1 for f in followups if f.is_retained == 1)
    return round((retained / len(followups)) * 100, 1) if followups else 0


@router.get("/state")
def state_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.SUPER_ADMIN, UserRole.STATE_ADMIN]:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    total_trainees = db.query(func.count(Trainee.id)).scalar()
    completed = db.query(func.count(Trainee.id)).filter(Trainee.status.in_(["COMPLETED", "CERTIFIED", "EMPLOYED"])).scalar()
    certified = db.query(func.count(Trainee.id)).filter(Trainee.status.in_(["CERTIFIED", "EMPLOYED"])).scalar()
    employed = db.query(func.count(Trainee.id)).filter(Trainee.status == "EMPLOYED").scalar()

    completion_rate = round((completed / total_trainees) * 100, 1) if total_trainees else 0
    certification_rate = round((certified / total_trainees) * 100, 1) if total_trainees else 0
    placement_rate = round((employed / total_trainees) * 100, 1) if total_trainees else 0
    median_time_to_job = _compute_time_to_job(db)
    retention_90 = _compute_retention(db, "90DAY")
    retention_180 = _compute_retention(db, "180DAY")
    retention_365 = _compute_retention(db, "365DAY")

    # Programme performance
    programmes = db.query(Programme).all()
    programme_stats = []
    for p in programmes:
        p_trainees = db.query(func.count(Trainee.id)).filter(Trainee.programme_id == p.id).scalar()
        p_employed = db.query(func.count(Trainee.id)).filter(
            Trainee.programme_id == p.id, Trainee.status == "EMPLOYED"
        ).scalar()
        p_placed = round((p_employed / p_trainees) * 100, 1) if p_trainees else 0
        programme_stats.append({
            "id": p.id,
            "name": p.name,
            "sector": p.sector,
            "total_trainees": p_trainees,
            "placement_rate": p_placed,
        })

    # District comparison
    districts = db.query(District).all()
    district_stats = []
    for d in districts:
        d_trainees = db.query(func.count(Trainee.id)).filter(Trainee.district_id == d.id).scalar()
        d_employed = db.query(func.count(Trainee.id)).filter(
            Trainee.district_id == d.id, Trainee.status == "EMPLOYED"
        ).scalar()
        d_placed = round((d_employed / d_trainees) * 100, 1) if d_trainees else 0
        district_stats.append({
            "id": d.id,
            "name": d.name,
            "total_trainees": d_trainees,
            "placement_rate": d_placed,
        })

    # Skill gaps
    skill_gaps = db.query(SkillGapAnalysis).order_by(SkillGapAnalysis.gap_score.desc()).limit(10).all()
    top_gaps = []
    for sg in skill_gaps:
        skill_name = sg.skill.name if sg.skill else "Unknown"
        top_gaps.append({
            "skill": skill_name,
            "gap_score": sg.gap_score,
            "gap_level": sg.gap_level,
            "training_coverage": sg.training_coverage,
            "market_demand": sg.market_demand,
        })

    # Alerts
    alerts = db.query(Alert).order_by(Alert.created_at.desc()).limit(10).all()
    alerts_list = []
    for a in alerts:
        alerts_list.append({
            "id": a.id,
            "severity": a.severity,
            "title": a.title,
            "description": a.description,
            "metric_value": a.metric_value,
            "metric_label": a.metric_label,
        })

    # Recommendations
    recommendations = db.query(Recommendation).order_by(Recommendation.created_at.desc()).limit(10).all()
    recs_list = []
    for r in recommendations:
        recs_list.append({
            "id": r.id,
            "priority": r.priority,
            "title": r.title,
            "problem": r.problem,
            "evidence": r.evidence,
            "recommendation": r.recommendation,
            "impact": r.impact,
        })

    result = {
        "total_trainees": total_trainees,
        "completion_rate": completion_rate,
        "certification_rate": certification_rate,
        "placement_rate": placement_rate,
        "median_time_to_job": median_time_to_job,
        "retention_90_day": retention_90,
        "retention_180_day": retention_180,
        "retention_365_day": retention_365,
        "job_relevance": 0,
        "programmes": programme_stats,
        "districts": district_stats,
        "skill_gaps": top_gaps,
        "alerts": alerts_list,
        "recommendations": recs_list,
        "is_demo": True,
    }

    # Add employer feedback insights
    insights = get_state_feedback_insights(db)
    result["employer_feedback_insights"] = insights

    return result


@router.get("/district")
def district_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.SUPER_ADMIN, UserRole.STATE_ADMIN, UserRole.DISTRICT_ADMIN]:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    district_id = current_user.district_id
    if current_user.role == UserRole.SUPER_ADMIN:
        district_id = None  # Super admin sees all

    base_filter = [Trainee.district_id == district_id] if district_id else []

    total_trainees = db.query(func.count(Trainee.id)).filter(*base_filter).scalar()
    active_programmes = db.query(func.count(func.distinct(Trainee.programme_id))).filter(*base_filter).scalar()
    completed = db.query(func.count(Trainee.id)).filter(
        Trainee.status.in_(["COMPLETED", "CERTIFIED", "EMPLOYED"]), *base_filter
    ).scalar()
    employed = db.query(func.count(Trainee.id)).filter(
        Trainee.status == "EMPLOYED", *base_filter
    ).scalar()

    completion_rate = round((completed / total_trainees) * 100, 1) if total_trainees else 0
    placement_rate = round((employed / total_trainees) * 100, 1) if total_trainees else 0
    median_time_to_job = _compute_time_to_job(db, district_id)
    retention_180 = _compute_retention(db, "180DAY", district_id)

    return {
        "district_id": district_id,
        "total_trainees": total_trainees,
        "active_programmes": active_programmes,
        "completion_rate": completion_rate,
        "placement_rate": placement_rate,
        "median_time_to_job": median_time_to_job,
        "retention_180_day": retention_180,
        "is_demo": True,
    }


@router.get("/trainer")
def trainer_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.SUPER_ADMIN, UserRole.TRAINER]:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    # Get trainees for trainer's programmes
    from app.models.trainee import Trainee as T
    query = db.query(T)
    if current_user.role == UserRole.TRAINER:
        query = query.filter(T.provider_id == current_user.organisation_id)

    total_trainees = query.count()
    training = query.filter(T.status == "TRAINING").count()
    completed = query.filter(T.status.in_(["COMPLETED", "CERTIFIED", "EMPLOYED"])).count()
    certified = query.filter(T.status.in_(["CERTIFIED", "EMPLOYED"])).count()

    # Get average attendance
    attendances = db.query(Attendance).join(T).filter(
        T.provider_id == current_user.organisation_id if current_user.role == UserRole.TRAINER else True
    ).all()
    avg_attendance = 0
    if attendances:
        by_trainee = {}
        for a in attendances:
            by_trainee.setdefault(a.trainee_id, []).append(a.status)
        rates = []
        for statuses in by_trainee.values():
            present = sum(1 for s in statuses if s == "PRESENT")
            rates.append((present / len(statuses)) * 100 if statuses else 0)
        avg_attendance = round(sum(rates) / len(rates), 1) if rates else 0

    # Pending assessments (trainees in training without recent assessment)
    pending_assessments = training  # Simplified

    # Pending feedback requests
    pending_feedback = db.query(func.count(FeedbackRequest.id)).filter(
        FeedbackRequest.trainer_id == current_user.id,
        FeedbackRequest.status == "PENDING"
    ).scalar() if current_user.role == UserRole.TRAINER else 0

    return {
        "total_trainees": total_trainees,
        "training": training,
        "completed": completed,
        "certified": certified,
        "avg_attendance": avg_attendance,
        "pending_assessments": pending_assessments,
        "pending_feedback": pending_feedback,
        "is_demo": True,
    }


@router.get("/employer")
def employer_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.SUPER_ADMIN, UserRole.EMPLOYER]:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    employer_id = current_user.organisation_id

    query = db.query(Employment).filter(Employment.employer_id == employer_id) if employer_id else db.query(Employment)
    total_employees = query.count()
    active = query.filter(Employment.employment_status == "ACTIVE").count()

    # Pending feedback
    from app.models.employment import EmployerFeedback
    feedback_ids = db.query(EmployerFeedback.employment_id).filter(
        EmployerFeedback.employer_id == employer_id
    ).all() if employer_id else []
    feedback_set = {f[0] for f in feedback_ids}
    pending_feedback = query.filter(
        ~Employment.id.in_(feedback_set) if feedback_set else True
    ).count()

    # Pending feedback requests
    pending_requests = db.query(func.count(FeedbackRequest.id)).filter(
        FeedbackRequest.employer_id == employer_id,
        FeedbackRequest.status == "PENDING"
    ).scalar() if employer_id else 0
    completed_requests = db.query(func.count(FeedbackRequest.id)).filter(
        FeedbackRequest.employer_id == employer_id,
        FeedbackRequest.status == "COMPLETED"
    ).scalar() if employer_id else 0

    return {
        "employer_id": employer_id,
        "total_employees": total_employees,
        "active_employees": active,
        "pending_feedback": pending_requests,
        "completed_feedback": completed_requests,
        "is_demo": True,
    }
