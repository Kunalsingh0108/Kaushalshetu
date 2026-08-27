"""
Alert Engine
Generates alerts from current data state.
"""
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.alert import Alert
from app.models.trainee import Trainee
from app.models.programme import Programme
from app.models.skill import SkillGapAnalysis
from app.models.employment import Employment, EmploymentFollowup
from app.models.district import District


def generate_alerts(db: Session):
    """Generate alerts from current data. Replaces old static alerts."""
    # Clear existing alerts
    db.query(Alert).delete()
    db.flush()

    programmes = db.query(Programme).all()
    created = 0

    for p in programmes:
        total = db.query(func.count(Trainee.id)).filter(Trainee.programme_id == p.id).scalar()
        if total == 0:
            continue

        employed = db.query(func.count(Trainee.id)).filter(
            Trainee.programme_id == p.id, Trainee.status == "EMPLOYED"
        ).scalar()
        placement_rate = round((employed / total) * 100, 1) if total else 0

        # LOW_PLACEMENT
        if placement_rate < 40:
            db.add(Alert(
                severity="CRITICAL", alert_type="LOW_PLACEMENT",
                title=f"{p.name}: Low placement rate ({placement_rate}%)",
                description=f"Only {employed} of {total} trainees placed across {p.name} programmes",
                programme_id=p.id, metric_value=f"{placement_rate}%", metric_label="Placement Rate",
            ))
            created += 1

        # LOW_RETENTION — check followups for this programme's trainees
        trainee_ids = [t.id for t in db.query(Trainee.id).filter(Trainee.programme_id == p.id).all()]
        if trainee_ids:
            followups_180 = db.query(EmploymentFollowup).filter(
                EmploymentFollowup.trainee_id.in_(trainee_ids),
                EmploymentFollowup.followup_type == "180DAY"
            ).all()
            if followups_180:
                retained = sum(1 for f in followups_180 if f.is_retained == 1)
                retention_180 = round((retained / len(followups_180)) * 100, 1)
                if retention_180 < 50:
                    db.add(Alert(
                        severity="CRITICAL", alert_type="LOW_RETENTION",
                        title=f"{p.name}: 180-day retention critically low ({retention_180}%)",
                        description=f"Only {retained}/{len(followups_180)} trainees retained at 6 months",
                        programme_id=p.id, metric_value=f"{retention_180}%", metric_label="180-Day Retention",
                    ))
                    created += 1

    # HIGH_SKILL_GAP
    high_gaps = db.query(SkillGapAnalysis).filter(
        SkillGapAnalysis.gap_level == "HIGH"
    ).order_by(SkillGapAnalysis.gap_score.desc()).limit(10).all()
    for sg in high_gaps:
        skill_name = sg.skill.name if sg.skill else "Unknown"
        prog_name = sg.programme.name if sg.programme else "All"
        db.add(Alert(
            severity="CRITICAL", alert_type="HIGH_SKILL_GAP",
            title=f"{skill_name} gap in {prog_name}",
            description=f"Training coverage {sg.training_coverage}% vs market demand {sg.market_demand}%",
            programme_id=sg.programme_id,
            metric_value=f"{round(sg.gap_score)}%", metric_label="Gap Score",
        ))
        created += 1

    db.flush()
    return created
