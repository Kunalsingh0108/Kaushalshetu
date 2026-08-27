from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date
from app.core.deps import get_current_user
from app.core.permissions import UserRole
from app.database.connection import get_db
from app.models.user import User
from app.models.trainee import Trainee
from app.models.organisation import Organisation
from app.models.employment import Employment
from app.models.training import Attendance, Assessment
from app.models.feedback_request import FeedbackRequest, Notification
from app.schemas.feedback import FeedbackRequestCreate
from app.utils.pagination import paginate
from app.utils.audit import log_action

router = APIRouter(prefix="/api/trainer", tags=["Trainer"])


@router.get("/feedback-requests")
def list_feedback_requests(
    page: int = 1,
    limit: int = 20,
    status: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.TRAINER, UserRole.SUPER_ADMIN]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    query = db.query(FeedbackRequest)
    if current_user.role == UserRole.TRAINER:
        query = query.filter(FeedbackRequest.trainer_id == current_user.id)
    if status:
        query = query.filter(FeedbackRequest.status == status)
    query = query.order_by(FeedbackRequest.created_at.desc())
    
    result = paginate(query, page, limit)
    items = []
    for fr in result["items"]:
        trainee = db.query(Trainee).filter(Trainee.id == fr.trainee_id).first()
        employer = db.query(Organisation).filter(Organisation.id == fr.employer_id).first()
        emp = db.query(Employment).filter(Employment.trainee_id == fr.trainee_id, Employment.employer_id == fr.employer_id).first()
        items.append({
            "id": fr.id,
            "trainee_id": fr.trainee_id,
            "trainee_code": trainee.trainee_code if trainee else None,
            "employer_id": fr.employer_id,
            "employer_name": employer.name if employer else None,
            "feedback_type": fr.feedback_type,
            "status": fr.status,
            "job_role": emp.job_role if emp else None,
            "requested_at": str(fr.requested_at) if fr.requested_at else None,
            "due_date": str(fr.due_date) if fr.due_date else None,
            "completed_at": str(fr.completed_at) if fr.completed_at else None,
        })
    result["items"] = items
    return result


@router.post("/feedback-requests", status_code=201)
def create_feedback_request(
    body: FeedbackRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.TRAINER, UserRole.SUPER_ADMIN]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    trainee = db.query(Trainee).filter(Trainee.id == body.trainee_id).first()
    if not trainee:
        raise HTTPException(status_code=404, detail="Trainee not found")
    if current_user.role == UserRole.TRAINER and trainee.provider_id != current_user.organisation_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    employment = db.query(Employment).filter(
        Employment.trainee_id == body.trainee_id,
        Employment.employer_id == body.employer_id
    ).first()
    if not employment:
        raise HTTPException(status_code=400, detail="No employment record found for this trainee and employer")
    
    valid_types = ["INITIAL", "30_DAY", "90_DAY", "180_DAY", "365_DAY"]
    if body.feedback_type not in valid_types:
        raise HTTPException(status_code=400, detail=f"Invalid feedback type. Must be one of: {valid_types}")
    
    existing = db.query(FeedbackRequest).filter(
        FeedbackRequest.trainee_id == body.trainee_id,
        FeedbackRequest.employer_id == body.employer_id,
        FeedbackRequest.feedback_type == body.feedback_type,
        FeedbackRequest.status == "PENDING"
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="A pending feedback request already exists for this trainee/employer/type")
    
    fr = FeedbackRequest(
        trainee_id=body.trainee_id,
        employer_id=body.employer_id,
        trainer_id=current_user.id,
        feedback_type=body.feedback_type,
        due_date=date.fromisoformat(body.due_date) if body.due_date else None,
        notes=body.notes,
    )
    db.add(fr)
    db.flush()
    
    # Create notification for employer
    employer_user = db.query(User).filter(
        User.organisation_id == body.employer_id,
        User.role == UserRole.EMPLOYER
    ).first()
    if employer_user:
        notification = Notification(
            user_id=employer_user.id,
            type="FEEDBACK_REQUEST",
            title=f"New {body.feedback_type} Feedback Request",
            message=f"Trainer has requested {body.feedback_type.replace('_', ' ').title()} feedback for trainee {trainee.trainee_code}",
            reference_id=fr.id,
            reference_type="feedback_request",
        )
        db.add(notification)
    db.commit()
    db.refresh(fr)
    
    log_action(db, current_user.id, "CREATE_FEEDBACK_REQUEST", "feedback_request", fr.id)
    
    return {
        "id": fr.id,
        "status": fr.status,
        "feedback_type": fr.feedback_type,
        "trainee_code": trainee.trainee_code,
    }


class TraineeCreateBody(BaseModel):
    trainee_code: str
    programme_id: int
    district_id: int
    education_level: str = "Graduate"
    age_group: str = "23-27"
    gender: str = "Male"
    cohort: str | None = None
    notes: str | None = None

@router.post("/trainees", status_code=201)
def create_trainee(
    body: TraineeCreateBody,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Trainer creates a new trainee record."""
    if current_user.role not in [UserRole.TRAINER, UserRole.SUPER_ADMIN]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    from app.models.programme import Programme
    from app.models.district import District as DistrictModel

    programme = db.query(Programme).filter(Programme.id == body.programme_id).first()
    if not programme:
        raise HTTPException(status_code=404, detail="Programme not found")

    district = db.query(DistrictModel).filter(DistrictModel.id == body.district_id).first()
    if not district:
        raise HTTPException(status_code=404, detail="District not found")

    existing = db.query(Trainee).filter(Trainee.trainee_code == body.trainee_code).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Trainee code {body.trainee_code} already exists")

    trainee = Trainee(
        trainee_code=body.trainee_code,
        programme_id=body.programme_id,
        district_id=body.district_id,
        provider_id=current_user.organisation_id,
        education_level=body.education_level,
        age_group=body.age_group,
        gender=body.gender,
        cohort=body.cohort or f"Cohort-{date.today().strftime('%Y-Q%m')}",
        status="ENROLLED",
        enrolled_date=date.today(),
        training_start_date=None,
        training_end_date=None,
    )
    db.add(trainee)
    db.commit()
    db.refresh(trainee)

    log_action(db, current_user.id, "CREATE_TRAINEE", "trainee", trainee.id)
    return {
        "id": trainee.id,
        "trainee_code": trainee.trainee_code,
        "status": trainee.status,
        "programme_name": programme.name,
        "district_name": district.name,
        "message": f"Trainee {trainee.trainee_code} created successfully",
    }


@router.get("/trainees")
def list_my_trainees(
    page: int = 1,
    limit: int = 20,
    status: str | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.TRAINER, UserRole.SUPER_ADMIN]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    query = db.query(Trainee)
    if current_user.role == UserRole.TRAINER:
        query = query.filter(Trainee.provider_id == current_user.organisation_id)
    if status:
        query = query.filter(Trainee.status == status)
    if search:
        query = query.filter(Trainee.trainee_code.ilike(f"%{search}%"))
    query = query.order_by(Trainee.id.desc())

    result = paginate(query, page, limit)
    items = []
    for t in result["items"]:
        attendance_count = db.query(func.count(Attendance.id)).filter(Attendance.trainee_id == t.id).scalar()
        present_count = db.query(func.count(Attendance.id)).filter(Attendance.trainee_id == t.id, Attendance.status == "PRESENT").scalar()
        attendance_pct = round((present_count / attendance_count) * 100, 1) if attendance_count else 0
        avg_assessment = db.query(func.avg(Assessment.score)).filter(Assessment.trainee_id == t.id).scalar()
        avg_assessment = round(float(avg_assessment), 1) if avg_assessment else 0
        emp = db.query(Employment).filter(Employment.trainee_id == t.id).first()
        items.append({
            "id": t.id,
            "trainee_code": t.trainee_code,
            "programme_name": t.programme.name if t.programme else None,
            "district_name": t.district.name if t.district else None,
            "status": t.status,
            "attendance": attendance_pct,
            "assessment": avg_assessment,
            "employer_name": emp.employer.name if emp and emp.employer else None,
            "employment_status": emp.employment_status if emp else None,
            "enrolled_date": str(t.enrolled_date) if t.enrolled_date else None,
        })
    result["items"] = items
    return result


class TrainingUpdateBody(BaseModel):
    training_start_date: str | None = None
    training_end_date: str | None = None
    completion_date: str | None = None
    certification_date: str | None = None
    status: str | None = None
    attendance_pct: float | None = None
    assessment_score: float | None = None
    remarks: str | None = None

@router.post("/trainees/{trainee_id}/update-training")
def update_training_info(
    trainee_id: int,
    body: TrainingUpdateBody,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.TRAINER, UserRole.SUPER_ADMIN]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    trainee = db.query(Trainee).filter(Trainee.id == trainee_id).first()
    if not trainee:
        raise HTTPException(status_code=404, detail="Trainee not found")
    if current_user.role == UserRole.TRAINER and trainee.provider_id != current_user.organisation_id:
        raise HTTPException(status_code=403, detail="Access denied")
    from datetime import date as date_type
    if body.training_start_date:
        trainee.training_start_date = date_type.fromisoformat(body.training_start_date)
    if body.training_end_date:
        trainee.training_end_date = date_type.fromisoformat(body.training_end_date)
    if body.completion_date:
        trainee.completion_date = date_type.fromisoformat(body.completion_date)
        if not trainee.status or trainee.status in ["ENROLLED", "TRAINING"]:
            trainee.status = "COMPLETED"
    if body.certification_date:
        trainee.certification_date = date_type.fromisoformat(body.certification_date)
        if trainee.status == "COMPLETED":
            trainee.status = "CERTIFIED"
    if body.status:
        valid = ["ENROLLED", "TRAINING", "COMPLETED", "CERTIFIED", "EMPLOYED"]
        if body.status not in valid:
            raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid}")
        trainee.status = body.status
    db.commit()
    log_action(db, current_user.id, "UPDATE_TRAINING", "trainee", trainee.id)
    return {"status": "updated", "trainee_code": trainee.trainee_code, "new_status": trainee.status}


@router.delete("/feedback-requests/{request_id}")
def cancel_feedback_request(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.TRAINER, UserRole.SUPER_ADMIN]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    fr = db.query(FeedbackRequest).filter(FeedbackRequest.id == request_id).first()
    if not fr:
        raise HTTPException(status_code=404, detail="Feedback request not found")
    if current_user.role == UserRole.TRAINER and fr.trainer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    if fr.status != "PENDING":
        raise HTTPException(status_code=400, detail="Can only cancel pending requests")
    fr.status = "CANCELLED"
    db.commit()
    log_action(db, current_user.id, "CANCEL_FEEDBACK_REQUEST", "feedback_request", fr.id)
    return {"status": "cancelled"}
