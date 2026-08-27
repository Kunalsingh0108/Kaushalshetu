"""
Recommendation Engine
Generates actionable recommendations from current data.
"""
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.alert import Recommendation
from app.models.trainee import Trainee
from app.models.programme import Programme
from app.models.skill import SkillGapAnalysis, ProgrammeSkill


def generate_recommendations(db: Session):
    """Generate recommendations from current data."""
    db.query(Recommendation).delete()
    db.flush()

    created = 0

    # For each programme with HIGH skill gaps, generate a recommendation
    programmes = db.query(Programme).all()
    for p in programmes:
        high_gaps = db.query(SkillGapAnalysis).filter(
            SkillGapAnalysis.programme_id == p.id,
            SkillGapAnalysis.gap_level == "HIGH"
        ).order_by(SkillGapAnalysis.gap_score.desc()).limit(3).all()

        if high_gaps:
            gap_skills = [g.skill.name for g in high_gaps if g.skill]
            gap_scores = [round(g.gap_score) for g in high_gaps]

            db.add(Recommendation(
                priority="HIGH",
                title=f"Address skill gaps in {p.name}",
                problem=f"Multiple HIGH skill gaps detected: {', '.join(gap_skills)}",
                evidence=f"Gap scores: {', '.join(str(s)+'%' for s in gap_scores)}",
                recommendation=f"Review and enhance curriculum coverage for: {', '.join(gap_skills)}",
                impact="Could improve placement rates by 10-20%",
                programme_id=p.id,
            ))
            created += 1

        # Low placement
        total = db.query(func.count(Trainee.id)).filter(Trainee.programme_id == p.id).scalar()
        if total == 0:
            continue
        employed = db.query(func.count(Trainee.id)).filter(
            Trainee.programme_id == p.id, Trainee.status == "EMPLOYED"
        ).scalar()
        placement = round((employed / total) * 100, 1)
        if placement < 40:
            db.add(Recommendation(
                priority="HIGH",
                title=f"Improve placement for {p.name}",
                problem=f"Placement rate is only {placement}%",
                evidence=f"{employed} of {total} trainees employed",
                recommendation="Review employer partnerships and job readiness training",
                impact="Target 60%+ placement rate",
                programme_id=p.id,
            ))
            created += 1

    # Generic recommendations
    total_gaps = db.query(SkillGapAnalysis).filter(SkillGapAnalysis.gap_level == "HIGH").count()
    if total_gaps > 5:
        db.add(Recommendation(
            priority="HIGH",
            title="System-wide skill gap intervention needed",
            problem=f"{total_gaps} HIGH skill gaps across all programmes",
            evidence="Multiple programmes showing significant training-market misalignment",
            recommendation="Conduct comprehensive curriculum review across all programmes",
            impact="Could improve overall platform metrics by 15-25%",
        ))
        created += 1

    db.flush()
    return created
