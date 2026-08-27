from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from app.core.deps import get_current_user
from app.core.permissions import UserRole
from app.database.connection import get_db
from app.models.user import User
from app.models.trainee import Trainee
from app.models.training import Attendance, Assessment, Certification
from app.models.employment import Employment, EmployerFeedback, EmploymentFollowup
from app.models.skill import Skill, ProgrammeSkill
from app.schemas.trainee import (
    TraineeCreate, TraineeUpdate, TraineeResponse,
    AttendanceCreate, AttendanceResponse,
    AssessmentCreate, AssessmentResponse,
)
from app.utils.pagination import paginate
from app.utils.audit import log_action

router = APIRouter(prefix="/api/trainees", tags=["Trainees"])


@router.get("")
def list_trainees(
    page: int = 1,
    limit: int = 20,
    status: str | None = None,
    programme_id: int | None = None,
    district_id: int | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Trainee)

    # Role-based filtering
    if current_user.role == UserRole.DISTRICT_ADMIN:
        query = query.filter(Trainee.district_id == current_user.district_id)
    elif current_user.role == UserRole.TRAINER:
        query = query.filter(Trainee.provider_id == current_user.organisation_id)
    elif current_user.role == UserRole.EMPLOYER:
        employed_ids = db.query(Employment.trainee_id).filter(
            Employment.employer_id == current_user.organisation_id
        ).subquery()
        query = query.filter(Trainee.id.in_(employed_ids))

    if status:
        query = query.filter(Trainee.status == status)
    if programme_id:
        query = query.filter(Trainee.programme_id == programme_id)
    if district_id:
        query = query.filter(Trainee.district_id == district_id)
    if search:
        query = query.filter(
            Trainee.trainee_code.ilike(f"%{search}%")
        )

    query = query.order_by(Trainee.id)
    result = paginate(query, page, limit)

    items = []
    for t in result["items"]:
        # Compute attendance percentage
        attendance_count = db.query(func.count(Attendance.id)).filter(
            Attendance.trainee_id == t.id
        ).scalar()
        present_count = db.query(func.count(Attendance.id)).filter(
            Attendance.trainee_id == t.id, Attendance.status == "PRESENT"
        ).scalar()
        attendance_pct = round((present_count / attendance_count) * 100, 1) if attendance_count else 0

        # Average assessment
        avg_assessment = db.query(func.avg(Assessment.score)).filter(
            Assessment.trainee_id == t.id
        ).scalar()
        avg_assessment = round(float(avg_assessment), 1) if avg_assessment else 0

        items.append({
            "id": t.id,
            "trainee_code": t.trainee_code,
            "programme_id": t.programme_id,
            "programme_name": t.programme.name if t.programme else None,
            "district_id": t.district_id,
            "district_name": t.district.name if t.district else None,
            "status": t.status,
            "enrolled_date": str(t.enrolled_date) if t.enrolled_date else None,
            "attendance": attendance_pct,
            "assessment": avg_assessment,
            "completion_date": str(t.completion_date) if t.completion_date else None,
            "education_level": t.education_level,
            "age_group": t.age_group,
            "gender": t.gender,
            "cohort": t.cohort,
        })

    result["items"] = items
    return result


@router.get("/{trainee_id}")
def get_trainee(
    trainee_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trainee = db.query(Trainee).filter(Trainee.id == trainee_id).first()
    if not trainee:
        raise HTTPException(status_code=404, detail="Trainee not found")

    # Check access
    if current_user.role == UserRole.DISTRICT_ADMIN and trainee.district_id != current_user.district_id:
        raise HTTPException(status_code=403, detail="Access denied")
    if current_user.role == UserRole.TRAINER and trainee.provider_id != current_user.organisation_id:
        raise HTTPException(status_code=403, detail="Access denied")
    if current_user.role == UserRole.EMPLOYER:
        employed = db.query(Employment).filter(
            Employment.trainee_id == trainee_id,
            Employment.employer_id == current_user.organisation_id,
        ).first()
        if not employed:
            raise HTTPException(status_code=403, detail="Access denied")

    # Attendance
    attendance_count = db.query(func.count(Attendance.id)).filter(Attendance.trainee_id == trainee_id).scalar()
    present_count = db.query(func.count(Attendance.id)).filter(
        Attendance.trainee_id == trainee_id, Attendance.status == "PRESENT"
    ).scalar()
    attendance_pct = round((present_count / attendance_count) * 100, 1) if attendance_count else 0

    # Assessments
    assessments = db.query(Assessment).filter(Assessment.trainee_id == trainee_id).all()
    avg_assessment = round(float(sum(a.score for a in assessments) / len(assessments)), 1) if assessments else 0

    # Certifications
    certs = db.query(Certification).filter(Certification.trainee_id == trainee_id).all()

    # Employment
    employment = db.query(Employment).filter(Employment.trainee_id == trainee_id).first()
    emp_data = None
    time_to_job = None
    if employment:
        emp_data = {
            "id": employment.id,
            "employer_id": employment.employer_id,
            "employer_name": employment.employer.name if employment.employer else None,
            "job_role": employment.job_role,
            "joining_date": str(employment.joining_date) if employment.joining_date else None,
            "employment_type": employment.employment_type,
            "employment_status": employment.employment_status,
            "verification_status": employment.verification_status,
        }
        if employment.joining_date and trainee.training_end_date:
            delta = (employment.joining_date - trainee.training_end_date).days
            time_to_job = max(0, delta)

    # Employer feedback
    feedback = db.query(EmployerFeedback).filter(EmployerFeedback.trainee_id == trainee_id).first()
    fb_data = None
    if feedback:
        fb_data = {
            "technical_skill_rating": feedback.technical_skill_rating,
            "communication_rating": feedback.communication_rating,
            "problem_solving_rating": feedback.problem_solving_rating,
            "work_readiness_rating": feedback.work_readiness_rating,
            "training_relevance": feedback.training_relevance,
            "skills_used": feedback.skills_used,
            "missing_skills": feedback.missing_skills,
            "comments": feedback.comments,
        }

    # Retention
    followups = db.query(EmploymentFollowup).filter(EmploymentFollowup.trainee_id == trainee_id).all()
    retention = {}
    for f in followups:
        retention[f.followup_type] = f.is_retained

    # Skill alignment
    programme_skills = db.query(ProgrammeSkill).filter(
        ProgrammeSkill.programme_id == trainee.programme_id
    ).all()
    skill_names = [ps.skill.name for ps in programme_skills if ps.skill]
    skill_alignment = {
        "programme_skills": skill_names,
        "coverage_scores": [ps.coverage_score for ps in programme_skills],
    }

    return {
        "id": trainee.id,
        "trainee_code": trainee.trainee_code,
        "district_id": trainee.district_id,
        "district_name": trainee.district.name if trainee.district else None,
        "programme_id": trainee.programme_id,
        "programme_name": trainee.programme.name if trainee.programme else None,
        "provider_id": trainee.provider_id,
        "status": trainee.status,
        "enrolled_date": str(trainee.enrolled_date) if trainee.enrolled_date else None,
        "training_start_date": str(trainee.training_start_date) if trainee.training_start_date else None,
        "training_end_date": str(trainee.training_end_date) if trainee.training_end_date else None,
        "completion_date": str(trainee.completion_date) if trainee.completion_date else None,
        "certification_date": str(trainee.certification_date) if trainee.certification_date else None,
        "education_level": trainee.education_level,
        "age_group": trainee.age_group,
        "gender": trainee.gender,
        "cohort": trainee.cohort,
        "attendance_percentage": attendance_pct,
        "assessment_score": avg_assessment,
        "certifications": [
            {"name": c.certification_name, "status": c.status, "issued_date": str(c.issued_date) if c.issued_date else None}
            for c in certs
        ],
        "employment": emp_data,
        "time_to_job": time_to_job,
        "employer_feedback": fb_data,
        "retention": retention,
        "skill_alignment": skill_alignment,
        "is_demo": True,
    }


@router.get("/{trainee_id}/timeline")
def get_trainee_timeline(
    trainee_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trainee = db.query(Trainee).filter(Trainee.id == trainee_id).first()
    if not trainee:
        raise HTTPException(status_code=404, detail="Trainee not found")

    timeline = []
    if trainee.enrolled_date:
        timeline.append({"stage": "Enrolled", "date": str(trainee.enrolled_date), "done": True})
    if trainee.training_start_date:
        timeline.append({"stage": "Training Started", "date": str(trainee.training_start_date), "done": True})
    if trainee.training_end_date:
        timeline.append({"stage": "Training Completed", "date": str(trainee.training_end_date), "done": True})
    if trainee.certification_date:
        timeline.append({"stage": "Certified", "date": str(trainee.certification_date), "done": True})

    employment = db.query(Employment).filter(Employment.trainee_id == trainee_id).first()
    if employment and employment.joining_date:
        timeline.append({"stage": "First Employment", "date": str(employment.joining_date), "done": True})

    # Follow-ups
    followups = db.query(EmploymentFollowup).filter(EmploymentFollowup.trainee_id == trainee_id).all()
    followup_map = {f.followup_type: f for f in followups}
    for ft in ["30DAY", "90DAY", "180DAY", "365DAY"]:
        if ft in followup_map:
            f = followup_map[ft]
            timeline.append({
                "stage": f"{ft.replace('DAY', '-Day Follow-up')}",
                "date": str(f.followup_date),
                "done": f.is_retained == 1,
            })

    # Fill missing stages
    stages_order = ["Enrolled", "Training Started", "Training Completed", "Certified", "First Employment",
                    "30DAY-Day Follow-up", "90DAY-Day Follow-up", "180DAY-Day Follow-up", "365DAY-Day Follow-up"]
    existing_stages = {s["stage"] for s in timeline}
    all_stages = [
        "Enrolled", "Training Started", "Training Completed", "Certified", "First Employment",
        "30-Day Follow-up", "90-Day Follow-up", "180-Day Follow-up", "365-Day Follow-up"
    ]
    final_timeline = []
    for stage in all_stages:
        found = next((t for t in timeline if t["stage"] == stage), None)
        if not found:
            # Map from the timeline format
            mapped = next((t for t in timeline if t["stage"].replace("DAY-Day", "Day") == stage), None)
            if mapped:
                final_timeline.append(mapped)
            else:
                final_timeline.append({"stage": stage, "date": None, "done": False})
        else:
            final_timeline.append(found)

    return {"trainee_code": trainee.trainee_code, "timeline": final_timeline}


@router.patch("/{trainee_id}")
def update_trainee(
    trainee_id: int,
    data: TraineeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trainee = db.query(Trainee).filter(Trainee.id == trainee_id).first()
    if not trainee:
        raise HTTPException(status_code=404, detail="Trainee not found")

    if current_user.role == UserRole.TRAINER and trainee.provider_id != current_user.organisation_id:
        raise HTTPException(status_code=403, detail="Access denied")
    if current_user.role not in [UserRole.SUPER_ADMIN, UserRole.STATE_ADMIN, UserRole.DISTRICT_ADMIN, UserRole.TRAINER]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(trainee, field, value)
    db.commit()
    db.refresh(trainee)
    log_action(db, current_user.id, "UPDATE_TRAINEE", "trainee", trainee.id)
    return {"status": "updated", "trainee_id": trainee.id}


# Attendance endpoints
@router.post("/{trainee_id}/attendance", response_model=AttendanceResponse)
def record_attendance(
    trainee_id: int,
    data: AttendanceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.SUPER_ADMIN, UserRole.TRAINER]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    attendance = Attendance(trainee_id=trainee_id, date=data.date, status=data.status)
    db.add(attendance)
    db.commit()
    db.refresh(attendance)
    log_action(db, current_user.id, "UPDATE_ATTENDANCE", "attendance", attendance.id)
    return attendance


# Assessment endpoints
@router.post("/{trainee_id}/assessments", response_model=AssessmentResponse)
def record_assessment(
    trainee_id: int,
    data: AssessmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in [UserRole.SUPER_ADMIN, UserRole.TRAINER]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    assessment = Assessment(
        trainee_id=trainee_id,
        assessment_name=data.assessment_name,
        score=data.score,
        max_score=data.max_score,
        assessment_date=data.assessment_date,
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)
    log_action(db, current_user.id, "UPDATE_ASSESSMENT", "assessment", assessment.id)
    return assessment
