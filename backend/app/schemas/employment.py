from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime, date


class EmploymentCreate(BaseModel):
    trainee_id: int
    employer_id: int
    job_id: Optional[int] = None
    job_role: Optional[str] = None
    joining_date: Optional[date] = None
    employment_type: Optional[str] = None
    salary_band: Optional[str] = None
    location: Optional[str] = None


class EmploymentUpdate(BaseModel):
    employment_status: Optional[str] = None
    verification_status: Optional[str] = None


class EmploymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    trainee_id: int
    employer_id: int
    job_id: Optional[int] = None
    job_role: Optional[str] = None
    joining_date: Optional[date] = None
    employment_type: Optional[str] = None
    salary_band: Optional[str] = None
    location: Optional[str] = None
    employment_status: Optional[str] = None
    verification_status: Optional[str] = None
    created_at: Optional[datetime] = None


class FollowupCreate(BaseModel):
    trainee_id: int
    employment_id: int
    followup_type: str
    followup_date: date
    is_retained: int
    notes: Optional[str] = None


class FollowupResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    trainee_id: int
    employment_id: int
    followup_type: str
    followup_date: date
    is_retained: int


class EmployerFeedbackCreate(BaseModel):
    trainee_id: int
    employer_id: int
    employment_id: Optional[int] = None
    technical_skill_rating: Optional[float] = None
    communication_rating: Optional[float] = None
    problem_solving_rating: Optional[float] = None
    work_readiness_rating: Optional[float] = None
    training_relevance: Optional[float] = None
    skills_used: Optional[str] = None
    missing_skills: Optional[str] = None
    comments: Optional[str] = None


class EmployerFeedbackResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    trainee_id: int
    employer_id: int
    employment_id: Optional[int] = None
    technical_skill_rating: Optional[float] = None
    communication_rating: Optional[float] = None
    problem_solving_rating: Optional[float] = None
    work_readiness_rating: Optional[float] = None
    training_relevance: Optional[float] = None
    skills_used: Optional[str] = None
    missing_skills: Optional[str] = None
    comments: Optional[str] = None
    created_at: Optional[datetime] = None
