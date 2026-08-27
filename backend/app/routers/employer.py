from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timezone
from app.core.deps import get_current_user
from app.core.permissions import UserRole
from app.database.connection import get_db
from app.models.user import User
from app.models.trainee import Trainee
from app.models.organisation import Organisation
from app.models.employment import Employment
from app.models.skill import Skill
from app.models.feedback_request import (
    FeedbackRequest, Notification, EmployerFeedbackV2, 
    EmployerFeedbackSkill, CourseRating
)
from app.utils.pagination import paginate
from app.utils.audit import log_action
from app.schemas.feedback import FeedbackSubmission
from app.services.feedback_service import process_feedback_submission

router = APIRouter(prefix="/api/employer", tags=["Employer"])


@router.get("/feedback-requests")
def list_feedback_requests(
    page: int = 1,
    limit: int = 20,
    status: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.EMPLOYER, UserRole.SUPER_ADMIN]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    query = db.query(FeedbackRequest)
    if current_user.role == UserRole.EMPLOYER:
        query = query.filter(FeedbackRequest.employer_id == current_user.organisation_id)
    if status:
        query = query.filter(FeedbackRequest.status == status)
    query = query.order_by(FeedbackRequest.created_at.desc())
    
    result = paginate(query, page, limit)
    items = []
    for fr in result["items"]:
        trainee = db.query(Trainee).filter(Trainee.id == fr.trainee_id).first()
        emp = db.query(Employment).filter(
            Employment.trainee_id == fr.trainee_id, 
            Employment.employer_id == fr.employer_id
        ).first()
        items.append({
            "id": fr.id,
            "trainee_id": fr.trainee_id,
            "trainee_code": trainee.trainee_code if trainee else None,
            "feedback_type": fr.feedback_type,
            "status": fr.status,
            "job_role": emp.job_role if emp else None,
            "requested_at": str(fr.requested_at) if fr.requested_at else None,
            "due_date": str(fr.due_date) if fr.due_date else None,
            "completed_at": str(fr.completed_at) if fr.completed_at else None,
            "notes": fr.notes,
        })
    result["items"] = items
    return result


@router.get("/feedback-requests/{request_id}")
def get_feedback_request(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.EMPLOYER, UserRole.SUPER_ADMIN]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    fr = db.query(FeedbackRequest).filter(FeedbackRequest.id == request_id).first()
    if not fr:
        raise HTTPException(status_code=404, detail="Feedback request not found")
    
    if current_user.role == UserRole.EMPLOYER and fr.employer_id != current_user.organisation_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    trainee = db.query(Trainee).filter(Trainee.id == fr.trainee_id).first()
    emp = db.query(Employment).filter(
        Employment.trainee_id == fr.trainee_id,
        Employment.employer_id == fr.employer_id
    ).first()
    
    from app.models.skill import ProgrammeSkill
    programme_skills = db.query(ProgrammeSkill).filter(
        ProgrammeSkill.programme_id == trainee.programme_id
    ).all() if trainee else []
    skills = [{"id": ps.skill.id, "name": ps.skill.name} for ps in programme_skills if ps.skill]
    
    return {
        "id": fr.id,
        "trainee_id": fr.trainee_id,
        "trainee_code": trainee.trainee_code if trainee else None,
        "feedback_type": fr.feedback_type,
        "status": fr.status,
        "job_role": emp.job_role if emp else None,
        "employer_name": current_user.organisation.name if current_user.organisation else None,
        "requested_at": str(fr.requested_at) if fr.requested_at else None,
        "due_date": str(fr.due_date) if fr.due_date else None,
        "notes": fr.notes,
        "available_skills": skills,
    }


@router.post("/feedback")
def submit_feedback(
    request_id: int,
    body: FeedbackSubmission,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.EMPLOYER, UserRole.SUPER_ADMIN]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    fr = db.query(FeedbackRequest).filter(FeedbackRequest.id == request_id).first()
    if not fr:
        raise HTTPException(status_code=404, detail="Feedback request not found")
    
    if current_user.role == UserRole.EMPLOYER and fr.employer_id != current_user.organisation_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    if fr.status != "PENDING":
        raise HTTPException(status_code=400, detail="Feedback has already been submitted for this request")
    
    emp = db.query(Employment).filter(
        Employment.trainee_id == fr.trainee_id,
        Employment.employer_id == fr.employer_id
    ).first()
    
    feedback = EmployerFeedbackV2(
        feedback_request_id=fr.id,
        trainee_id=fr.trainee_id,
        employer_id=fr.employer_id,
        employment_id=emp.id if emp else None,
        technical_rating=body.technical_rating,
        communication_rating=body.communication_rating,
        problem_solving_rating=body.problem_solving_rating,
        work_readiness_rating=body.work_readiness_rating,
        professionalism_rating=body.professionalism_rating,
        adaptability_rating=body.adaptability_rating,
        training_relevance_rating=body.training_relevance_rating,
        job_preparation_rating=body.job_preparation_rating,
        technical_relevance_rating=body.technical_relevance_rating,
        industry_alignment_rating=body.industry_alignment_rating,
        comments=body.comments,
    )
    db.add(feedback)
    db.flush()
    
    if body.skills_used:
        for skill_id in body.skills_used:
            skill = db.query(Skill).filter(Skill.id == skill_id).first()
            if skill:
                db.add(EmployerFeedbackSkill(feedback_id=feedback.id, skill_id=skill_id, skill_type="USED"))
    
    if body.missing_skills:
        for skill_id in body.missing_skills:
            skill = db.query(Skill).filter(Skill.id == skill_id).first()
            if skill:
                db.add(EmployerFeedbackSkill(feedback_id=feedback.id, skill_id=skill_id, skill_type="MISSING"))
    
    fr.status = "COMPLETED"
    fr.completed_at = datetime.now(timezone.utc)
    
    trainee = db.query(Trainee).filter(Trainee.id == fr.trainee_id).first()
    db.add(Notification(
        user_id=fr.trainer_id,
        type="FEEDBACK_COMPLETED",
        title=f"Feedback Received - {fr.feedback_type}",
        message=f"Employer feedback received for trainee {trainee.trainee_code if trainee else 'Unknown'}",
        reference_id=fr.id,
        reference_type="feedback_request",
    ))
    
    # Trigger analytics pipeline
    trainee = db.query(Trainee).filter(Trainee.id == fr.trainee_id).first()
    process_feedback_submission(db, feedback, fr, trainee)

    db.commit()
    db.refresh(feedback)
    log_action(db, current_user.id, "SUBMIT_FEEDBACK", "employer_feedback_v2", feedback.id)
    return {"status": "success", "feedback_id": feedback.id, "message": "Feedback submitted successfully"}
