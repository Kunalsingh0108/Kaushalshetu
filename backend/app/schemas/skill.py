from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime


class SkillBase(BaseModel):
    name: str
    category: Optional[str] = None
    description: Optional[str] = None


class SkillCreate(SkillBase):
    pass


class SkillResponse(SkillBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: Optional[datetime] = None


class SkillAliasCreate(BaseModel):
    skill_id: int
    alias: str


class ProgrammeSkillCreate(BaseModel):
    programme_id: int
    skill_id: int
    coverage_score: Optional[float] = None


class ProgrammeSkillResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    programme_id: int
    skill_id: int
    coverage_score: Optional[float] = None


class JobBase(BaseModel):
    title: str
    industry: Optional[str] = None
    description: Optional[str] = None
    salary_band: Optional[str] = None
    location: Optional[str] = None


class JobCreate(JobBase):
    pass


class JobResponse(JobBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: Optional[datetime] = None


class JobSkillCreate(BaseModel):
    job_id: int
    skill_id: int
    importance: Optional[float] = None


class LabourMarketDemandCreate(BaseModel):
    district_id: Optional[int] = None
    industry: Optional[str] = None
    job_role: Optional[str] = None
    skill_id: int
    demand_score: Optional[float] = None
    demand_level: Optional[str] = None
    time_period: Optional[str] = None


class LabourMarketDemandResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    district_id: Optional[int] = None
    industry: Optional[str] = None
    job_role: Optional[str] = None
    skill_id: int
    demand_score: Optional[float] = None
    demand_level: Optional[str] = None
    time_period: Optional[str] = None


class SkillGapResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    skill_id: int
    programme_id: Optional[int] = None
    district_id: Optional[int] = None
    training_coverage: Optional[float] = None
    job_demand: Optional[float] = None
    employer_demand: Optional[float] = None
    market_demand: Optional[float] = None
    gap_score: Optional[float] = None
    gap_level: Optional[str] = None
    calculated_at: Optional[datetime] = None
    skill_name: Optional[str] = None
    programme_name: Optional[str] = None
    district_name: Optional[str] = None


class SkillMatchResult(BaseModel):
    alignment_score: float
    matched_skills: list[str]
    missing_skills: list[str]
    extra_skills: list[str]
