from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.deps import get_current_user
from app.core.permissions import UserRole
from app.database.connection import get_db
from app.models.user import User
from app.models.skill import Skill, SkillAlias, ProgrammeSkill, JobSkill, LabourMarketDemand, SkillGapAnalysis, Job
from app.models.programme import Programme
from app.models.trainee import Trainee
from app.models.employment import EmployerFeedback
from app.schemas.skill import SkillCreate, SkillResponse, SkillMatchResult
from app.utils.pagination import paginate
from app.utils.audit import log_action

router = APIRouter(prefix="/api/skills", tags=["Skills"])


@router.get("")
def list_skills(
    page: int = 1,
    limit: int = 50,
    search: str | None = None,
    category: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Skill)
    if search:
        query = query.filter(Skill.name.ilike(f"%{search}%"))
    if category:
        query = query.filter(Skill.category == category)
    query = query.order_by(Skill.name)
    result = paginate(query, page, limit)
    result["items"] = [
        {
            "id": s.id,
            "name": s.name,
            "category": s.category,
            "description": s.description,
            "aliases": [a.alias for a in s.aliases],
        }
        for s in result["items"]
    ]
    return result


@router.post("", response_model=SkillResponse, status_code=201)
def create_skill(
    data: SkillCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != UserRole.SUPER_ADMIN:
        raise HTTPException(status_code=403, detail="Only super admin can create skills")
    existing = db.query(Skill).filter(Skill.name == data.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Skill already exists")
    skill = Skill(**data.model_dump())
    db.add(skill)
    db.commit()
    db.refresh(skill)
    log_action(db, current_user.id, "CREATE_SKILL", "skill", skill.id)
    return skill


@router.get("/gaps")
def get_skill_gaps(
    programme_id: int | None = None,
    district_id: int | None = None,
    industry: str | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(SkillGapAnalysis)
    if programme_id:
        query = query.filter(SkillGapAnalysis.programme_id == programme_id)
    if district_id:
        query = query.filter(SkillGapAnalysis.district_id == district_id)

    gaps = query.all()

    items = []
    for sg in gaps:
        skill_name = sg.skill.name if sg.skill else "Unknown"
        if search and search.lower() not in skill_name.lower():
            continue
        items.append({
            "id": sg.id,
            "skill_id": sg.skill_id,
            "skill_name": skill_name,
            "programme_id": sg.programme_id,
            "programme_name": sg.programme.name if sg.programme else None,
            "district_id": sg.district_id,
            "district_name": sg.district.name if sg.district else None,
            "training_coverage": sg.training_coverage,
            "job_demand": sg.job_demand,
            "employer_demand": sg.employer_demand,
            "market_demand": sg.market_demand,
            "gap_score": sg.gap_score,
            "gap_level": sg.gap_level,
        })

    # Summary
    critical = sum(1 for i in items if i["gap_level"] == "HIGH")
    high = sum(1 for i in items if i["gap_level"] == "MEDIUM")
    low = sum(1 for i in items if i["gap_level"] == "LOW")
    matched = sum(1 for i in items if i["gap_level"] == "LOW" and i["gap_score"] is not None and i["gap_score"] <= 10)

    return {
        "items": items,
        "summary": {
            "critical_gaps": critical,
            "moderate_gaps": high,
            "low_gaps": low,
            "matched": matched,
        },
        "total": len(items),
    }


@router.get("/match")
def match_skills(
    programme_id: int,
    job_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Match programme skills against job requirements."""
    programme_skills = db.query(ProgrammeSkill).filter(
        ProgrammeSkill.programme_id == programme_id
    ).all()
    p_skill_names = {ps.skill.name.lower(): ps for ps in programme_skills if ps.skill}

    if job_id:
        job_skills = db.query(JobSkill).filter(JobSkill.job_id == job_id).all()
        j_skill_names = {js.skill.name.lower(): js for js in job_skills if js.skill}
    else:
        j_skill_names = {}

    matched = []
    missing = []
    extra = []

    for sname in p_skill_names:
        if sname in j_skill_names:
            matched.append(sname.title())
        else:
            extra.append(sname.title())

    for sname in j_skill_names:
        if sname not in p_skill_names:
            missing.append(sname.title())

    total = len(set(list(p_skill_names.keys()) + list(j_skill_names.keys())))
    alignment = round((len(matched) / total) * 100, 1) if total else 0

    return SkillMatchResult(
        alignment_score=alignment,
        matched_skills=matched,
        missing_skills=missing,
        extra_skills=extra,
    )


# Labour market demand
@router.get("/labour-market")
def list_labour_demand(
    district_id: int | None = None,
    industry: str | None = None,
    skill_id: int | None = None,
    demand_level: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(LabourMarketDemand)
    if district_id:
        query = query.filter(LabourMarketDemand.district_id == district_id)
    if industry:
        query = query.filter(LabourMarketDemand.industry == industry)
    if skill_id:
        query = query.filter(LabourMarketDemand.skill_id == skill_id)
    if demand_level:
        query = query.filter(LabourMarketDemand.demand_level == demand_level)

    demands = query.all()
    return [
        {
            "id": d.id,
            "district_id": d.district_id,
            "industry": d.industry,
            "job_role": d.job_role,
            "skill_id": d.skill_id,
            "skill_name": d.skill.name if d.skill else None,
            "demand_score": d.demand_score,
            "demand_level": d.demand_level,
            "time_period": d.time_period,
        }
        for d in demands
    ]
