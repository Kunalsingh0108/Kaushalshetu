"""
Skill Gap Engine
Compares training coverage, market demand, employer signals, and job requirements
to calculate skill gap scores for programmes.
"""
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.skill import Skill, ProgrammeSkill, LabourMarketDemand, SkillGapAnalysis, JobSkill
from app.models.feedback_request import EmployerFeedbackV2, EmployerFeedbackSkill
from app.models.programme import Programme


def recalculate_skill_gaps(db: Session, programme_id: int | None = None):
    """
    For each (programme, skill) pair:
    1. training_coverage = ProgrammeSkill.coverage_score
    2. market_demand = avg(LabourMarketDemand.demand_score)
    3. employer_signal = feedbacks reporting MISSING / total feedbacks with that skill
    4. gap_score = weighted combination
    5. gap_level = HIGH/MEDIUM/LOW
    """
    query = db.query(ProgrammeSkill)
    if programme_id:
        query = query.filter(ProgrammeSkill.programme_id == programme_id)
    programme_skills = query.all()

    # Get total employer feedbacks per programme for normalization
    programme_feedback_counts = {}
    all_feedbacks = db.query(EmployerFeedbackV2).all()
    for fb in all_feedbacks:
        # Find trainee's programme
        from app.models.trainee import Trainee
        t = db.query(Trainee).filter(Trainee.id == fb.trainee_id).first()
        if t:
            programme_feedback_counts.setdefault(t.programme_id, 0)
            programme_feedback_counts[t.programme_id] += 1

    # Count MISSING skills per (programme, skill)
    missing_counts = {}
    used_counts = {}
    for fb in all_feedbacks:
        from app.models.trainee import Trainee
        t = db.query(Trainee).filter(Trainee.id == fb.trainee_id).first()
        if not t:
            continue
        fb_skills = db.query(EmployerFeedbackSkill).filter(
            EmployerFeedbackSkill.feedback_id == fb.id
        ).all()
        for fs in fb_skills:
            key = (t.programme_id, fs.skill_id)
            if fs.skill_type == "MISSING":
                missing_counts[key] = missing_counts.get(key, 0) + 1
            elif fs.skill_type == "USED":
                used_counts[key] = used_counts.get(key, 0) + 1

    created_or_updated = 0
    for ps in programme_skills:
        skill_id = ps.skill_id
        prog_id = ps.programme_id
        training_coverage = ps.coverage_score or 50

        # Market demand
        demands = db.query(LabourMarketDemand).filter(
            LabourMarketDemand.skill_id == skill_id
        ).all()
        market_demand = sum(d.demand_score for d in demands) / len(demands) if demands else 50.0

        # Employer signal (missing = high gap signal)
        total_prog_feedback = programme_feedback_counts.get(prog_id, 0)
        key = (prog_id, skill_id)
        miss_ct = missing_counts.get(key, 0)
        use_ct = used_counts.get(key, 0)
        employer_signal = (miss_ct / total_prog_feedback * 100) if total_prog_feedback > 0 else 0

        # Job demand from job skills
        job_skills = db.query(JobSkill).filter(JobSkill.skill_id == skill_id).all()
        job_demand = sum(js.importance or 50 for js in job_skills) / len(job_skills) if job_skills else 50.0

        # Gap score: higher = bigger gap
        # Weights: training deficiency 25%, job requirement 25%, employer signal 25%, market demand 25%
        training_deficiency = max(0, 100 - training_coverage)
        job_gap = max(0, 100 - job_demand)
        market_gap = max(0, 100 - market_demand)

        gap_score = (
            training_deficiency * 0.25 +
            job_gap * 0.25 +
            employer_signal * 0.25 +
            market_gap * 0.25
        )
        gap_score = round(min(100, max(0, gap_score)), 1)

        if gap_score > 30:
            gap_level = "HIGH"
        elif gap_score > 15:
            gap_level = "MEDIUM"
        else:
            gap_level = "LOW"

        # Upsert
        existing = db.query(SkillGapAnalysis).filter(
            SkillGapAnalysis.programme_id == prog_id,
            SkillGapAnalysis.skill_id == skill_id,
        ).first()

        if existing:
            existing.training_coverage = round(training_coverage, 1)
            existing.job_demand = round(job_demand, 1)
            existing.employer_demand = round(employer_signal, 1)
            existing.market_demand = round(market_demand, 1)
            existing.gap_score = gap_score
            existing.gap_level = gap_level
        else:
            db.add(SkillGapAnalysis(
                skill_id=skill_id,
                programme_id=prog_id,
                training_coverage=round(training_coverage, 1),
                job_demand=round(job_demand, 1),
                employer_demand=round(employer_signal, 1),
                market_demand=round(market_demand, 1),
                gap_score=gap_score,
                gap_level=gap_level,
            ))
        created_or_updated += 1

    db.flush()
    return created_or_updated
