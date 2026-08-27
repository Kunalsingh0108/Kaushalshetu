"""
Analytics Service
Computes programme, district, and state-level analytics incorporating employer feedback.
"""
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.trainee import Trainee
from app.models.programme import Programme
from app.models.employment import Employment, EmploymentFollowup, EmployerFeedback
from app.models.feedback_request import EmployerFeedbackV2, EmployerFeedbackSkill, CourseRating
from app.models.skill import SkillGapAnalysis, ProgrammeSkill
from app.models.district import District


def compute_programme_analytics(db: Session, programme_id: int):
    """Compute comprehensive programme analytics including V2 feedback."""
    programme = db.query(Programme).filter(Programme.id == programme_id).first()
    if not programme:
        return None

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
    trainee_ids = [t.id for t in db.query(Trainee.id).filter(Trainee.programme_id == programme_id).all()]
    time_to_job_values = []
    if trainee_ids:
        employments = db.query(Employment).filter(Employment.trainee_id.in_(trainee_ids)).all()
        for emp in employments:
            t = db.query(Trainee).filter(Trainee.id == emp.trainee_id).first()
            if t and emp.joining_date and t.training_end_date:
                delta = (emp.joining_date - t.training_end_date).days
                if delta >= 0:
                    time_to_job_values.append(delta)
    median_time_to_job = sorted(time_to_job_values)[len(time_to_job_values)//2] if time_to_job_values else 0

    # Retention
    def retention_rate(followup_type):
        if not trainee_ids:
            return 0
        followups = db.query(EmploymentFollowup).filter(
            EmploymentFollowup.trainee_id.in_(trainee_ids),
            EmploymentFollowup.followup_type == followup_type
        ).all()
        if not followups:
            return 0
        retained = sum(1 for f in followups if f.is_retained == 1)
        return round((retained / len(followups)) * 100, 1)

    # Employer feedback from V2
    v2_feedbacks = db.query(EmployerFeedbackV2).filter(
        EmployerFeedbackV2.trainee_id.in_(trainee_ids)
    ).all() if trainee_ids else []

    avg_ratings = {}
    if v2_feedbacks:
        for field in ["technical_rating", "communication_rating", "problem_solving_rating",
                       "work_readiness_rating", "training_relevance_rating"]:
            values = [getattr(fb, field, None) for fb in v2_feedbacks if getattr(fb, field, None)]
            avg_ratings[field] = round(sum(values) / len(values), 1) if values else 0

    # Skills used vs missing from V2
    skills_used_count = 0
    skills_missing_count = 0
    if v2_feedbacks:
        for fb in v2_feedbacks:
            fb_skills = db.query(EmployerFeedbackSkill).filter(
                EmployerFeedbackSkill.feedback_id == fb.id
            ).all()
            for fs in fb_skills:
                if fs.skill_type == "USED":
                    skills_used_count += 1
                elif fs.skill_type == "MISSING":
                    skills_missing_count += 1

    # Programme skills alignment
    programme_skills = db.query(ProgrammeSkill).filter(ProgrammeSkill.programme_id == programme_id).all()
    skill_names = [ps.skill.name for ps in programme_skills if ps.skill]
    skill_coverage = [ps.coverage_score for ps in programme_skills]

    # Skill gaps
    gaps = db.query(SkillGapAnalysis).filter(SkillGapAnalysis.programme_id == programme_id).all()
    top_gaps = [
        {"skill": g.skill.name if g.skill else "Unknown", "gap_score": g.gap_score, "gap_level": g.gap_level}
        for g in sorted(gaps, key=lambda x: x.gap_score or 0, reverse=True)[:5]
    ]

    # Course ratings
    course_ratings = db.query(CourseRating).filter(CourseRating.programme_id == programme_id).all()
    avg_course_relevance = 0
    if course_ratings:
        vals = [cr.course_relevance for cr in course_ratings if cr.course_relevance]
        avg_course_relevance = round(sum(vals) / len(vals), 1) if vals else 0

    return {
        "programme_id": programme_id,
        "name": programme.name,
        "sector": programme.sector,
        "total_trainees": total,
        "completion_rate": completion_rate,
        "certification_rate": certification_rate,
        "placement_rate": placement_rate,
        "median_time_to_job": median_time_to_job,
        "retention_30_day": retention_rate("30DAY"),
        "retention_90_day": retention_rate("90DAY"),
        "retention_180_day": retention_rate("180DAY"),
        "retention_365_day": retention_rate("365DAY"),
        "avg_employer_ratings": avg_ratings,
        "skills_used_count": skills_used_count,
        "skills_missing_count": skills_missing_count,
        "programme_skills": skill_names,
        "skill_coverage": skill_coverage,
        "top_gaps": top_gaps,
        "avg_course_relevance": avg_course_relevance,
        "is_demo": True,
    }


def get_state_feedback_insights(db: Session):
    """Aggregate employer feedback insights for state dashboard."""
    all_v2 = db.query(EmployerFeedbackV2).all()
    if not all_v2:
        return {"avg_ratings": {}, "top_missing_skills": [], "feedback_count": 0}

    # Average ratings
    fields = ["technical_rating", "communication_rating", "problem_solving_rating",
              "work_readiness_rating", "training_relevance_rating"]
    avg_ratings = {}
    for field in fields:
        vals = [getattr(fb, field, None) for fb in all_v2 if getattr(fb, field, None)]
        avg_ratings[field] = round(sum(vals) / len(vals), 1) if vals else 0

    # Top missing skills
    missing_skill_counts = {}
    for fb in all_v2:
        fb_skills = db.query(EmployerFeedbackSkill).filter(
            EmployerFeedbackSkill.feedback_id == fb.id,
            EmployerFeedbackSkill.skill_type == "MISSING"
        ).all()
        for fs in fb_skills:
            name = fs.skill.name if fs.skill else f"Skill#{fs.skill_id}"
            missing_skill_counts[name] = missing_skill_counts.get(name, 0) + 1

    top_missing = sorted(missing_skill_counts.items(), key=lambda x: x[1], reverse=True)[:10]

    return {
        "avg_ratings": avg_ratings,
        "top_missing_skills": [{"skill": name, "count": count} for name, count in top_missing],
        "feedback_count": len(all_v2),
    }
