from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.deps import get_current_user
from app.core.permissions import UserRole
from app.database.connection import get_db
from app.models.user import User
from app.models.trainee import Trainee
from app.models.employment import Employment, EmploymentFollowup, EmployerFeedback
from app.models.organisation import Organisation
from app.schemas.employment import (
    EmploymentCreate, EmploymentUpdate, EmploymentResponse,
    FollowupCreate, FollowupResponse,
    EmployerFeedbackCreate, EmployerFeedbackResponse,
)
from app.utils.audit import log_action

router = APIRouter(prefix="/api/employment", tags=["Employment"])


@router.get("")
def list_employment(
    page: int = 1,
    limit: int = 20,
    employer_id: int | None = None,
    verification_status: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Employment)

    if current_user.role == UserRole.EMPLOYER:
        query = query.filter(Employment.employer_id == current_user.organisation_id)
    if employer_id:
        query = query.filter(Employment.employer_id == employer_id)
    if verification_status:
        query = query.filter(Employment.verification_status == verification_status)

    query = query.order_by(Employment.id.desc())
    total = query.count()
    items = query.offset((page - 1) * limit).limit(limit).all()

    return {
        "items": [
            {
                "id": e.id,
                "trainee_id": e.trainee_id,
                "trainee_code": e.trainee.trainee_code if e.trainee else None,
                "employer_id": e.employer_id,
                "employer_name": e.employer.name if e.employer else None,
                "job_role": e.job_role,
                "joining_date": str(e.joining_date) if e.joining_date else None,
                "employment_type": e.employment_type,
                "employment_status": e.employment_status,
                "verification_status": e.verification_status,
                "location": e.location,
            }
            for e in items
        ],
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": (total + limit - 1) // limit if total else 1,
    }


@router.post("", response_model=EmploymentResponse, status_code=201)
def create_employment(
    data: EmploymentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.SUPER_ADMIN, UserRole.EMPLOYER]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    employment = Employment(**data.model_dump())
    db.add(employment)
    db.commit()
    db.refresh(employment)

    # Update trainee status
    trainee = db.query(Trainee).filter(Trainee.id == data.trainee_id).first()
    if trainee:
        trainee.status = "EMPLOYED"
        db.commit()

    log_action(db, current_user.id, "CREATE_EMPLOYMENT", "employment", employment.id)
    return employment


@router.patch("/{employment_id}")
def update_employment(
    employment_id: int,
    data: EmploymentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.SUPER_ADMIN, UserRole.EMPLOYER]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    employment = db.query(Employment).filter(Employment.id == employment_id).first()
    if not employment:
        raise HTTPException(status_code=404, detail="Employment record not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(employment, field, value)
    db.commit()
    log_action(db, current_user.id, "UPDATE_EMPLOYMENT", "employment", employment.id)
    return {"status": "updated"}


# Follow-up endpoints
@router.post("/followups", response_model=FollowupResponse, status_code=201)
def create_followup(
    data: FollowupCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.SUPER_ADMIN, UserRole.EMPLOYER]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    followup = EmploymentFollowup(**data.model_dump())
    db.add(followup)
    db.commit()
    db.refresh(followup)
    log_action(db, current_user.id, "CREATE_FOLLOWUP", "followup", followup.id)
    return followup


@router.get("/followups")
def list_followups(
    trainee_id: int | None = None,
    followup_type: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(EmploymentFollowup)
    if current_user.role == UserRole.EMPLOYER:
        employed_ids = db.query(Employment.trainee_id).filter(
            Employment.employer_id == current_user.organisation_id
        ).subquery()
        query = query.filter(EmploymentFollowup.trainee_id.in_(employed_ids))
    if trainee_id:
        query = query.filter(EmploymentFollowup.trainee_id == trainee_id)
    if followup_type:
        query = query.filter(EmploymentFollowup.followup_type == followup_type)

    followups = query.all()
    return [
        {
            "id": f.id,
            "trainee_id": f.trainee_id,
            "employment_id": f.employment_id,
            "followup_type": f.followup_type,
            "followup_date": str(f.followup_date),
            "is_retained": f.is_retained,
        }
        for f in followups
    ]


# Employer Feedback endpoints
@router.post("/feedback", response_model=EmployerFeedbackResponse, status_code=201)
def create_feedback(
    data: EmployerFeedbackCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.SUPER_ADMIN, UserRole.EMPLOYER]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    feedback = EmployerFeedback(**data.model_dump())
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    log_action(db, current_user.id, "CREATE_FEEDBACK", "employer_feedback", feedback.id)
    return feedback


@router.get("/feedback")
def list_feedback(
    trainee_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(EmployerFeedback)
    if current_user.role == UserRole.EMPLOYER:
        query = query.filter(EmployerFeedback.employer_id == current_user.organisation_id)
    if trainee_id:
        query = query.filter(EmployerFeedback.trainee_id == trainee_id)

    feedbacks = query.all()
    return [
        {
            "id": f.id,
            "trainee_id": f.trainee_id,
            "employer_id": f.employer_id,
            "technical_skill_rating": f.technical_skill_rating,
            "communication_rating": f.communication_rating,
            "problem_solving_rating": f.problem_solving_rating,
            "work_readiness_rating": f.work_readiness_rating,
            "training_relevance": f.training_relevance,
            "skills_used": f.skills_used,
            "missing_skills": f.missing_skills,
            "comments": f.comments,
            "created_at": str(f.created_at) if f.created_at else None,
        }
        for f in feedbacks
    ]
