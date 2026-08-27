"""
Feedback Service
Processes employer feedback submission and triggers downstream analytics.
"""
from sqlalchemy.orm import Session
from app.models.feedback_request import CourseRating
from app.models.trainee import Trainee
from app.services.skill_gap_engine import recalculate_skill_gaps
from app.services.alert_engine import generate_alerts
from app.services.recommendation_engine import generate_recommendations


def process_feedback_submission(db: Session, feedback, feedback_request, trainee):
    """
    Called after employer submits V2 feedback.
    Triggers: course rating → skill gap recalc → alerts → recommendations.
    """
    # 1. Create CourseRating from feedback
    course_rating = CourseRating(
        programme_id=trainee.programme_id,
        employer_id=feedback.employer_id,
        trainee_id=trainee.id,
        feedback_request_id=feedback_request.id,
        course_relevance=feedback.training_relevance_rating,
        job_preparation=feedback.job_preparation_rating,
        technical_relevance=feedback.technical_relevance_rating,
        industry_alignment=feedback.industry_alignment_rating,
        recommendation_score=feedback.training_relevance_rating,
        comments=feedback.comments,
    )
    db.add(course_rating)
    db.flush()

    # 2. Recalculate skill gaps for this programme
    recalculate_skill_gaps(db, programme_id=trainee.programme_id)

    # 3. Regenerate alerts
    generate_alerts(db)

    # 4. Regenerate recommendations
    generate_recommendations(db)

    db.flush()
    return {
        "course_rating_created": True,
        "skill_gaps_recalculated": True,
        "alerts_regenerated": True,
        "recommendations_regenerated": True,
    }
