from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime, date


class TraineeBase(BaseModel):
    trainee_code: str
    district_id: int
    education_level: Optional[str] = None
    age_group: Optional[str] = None
    gender: Optional[str] = None
    programme_id: int
    provider_id: int
    cohort: Optional[str] = None


class TraineeCreate(TraineeBase):
    enrolled_date: Optional[date] = None


class TraineeUpdate(BaseModel):
    education_level: Optional[str] = None
    age_group: Optional[str] = None
    status: Optional[str] = None
    training_start_date: Optional[date] = None
    training_end_date: Optional[date] = None
    completion_date: Optional[date] = None
    certification_date: Optional[date] = None


class TraineeResponse(TraineeBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str
    enrolled_date: Optional[date] = None
    training_start_date: Optional[date] = None
    training_end_date: Optional[date] = None
    completion_date: Optional[date] = None
    certification_date: Optional[date] = None
    created_at: Optional[datetime] = None


class AttendanceCreate(BaseModel):
    trainee_id: int
    date: date
    status: str


class AttendanceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    trainee_id: int
    date: date
    status: str


class AssessmentCreate(BaseModel):
    trainee_id: int
    assessment_name: str
    score: float
    max_score: float = 100
    assessment_date: Optional[date] = None


class AssessmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    trainee_id: int
    assessment_name: str
    score: float
    max_score: float
    assessment_date: Optional[date] = None


class CertificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    trainee_id: int
    certification_name: str
    issued_date: Optional[date] = None
    status: str


class TraineeTimeline(BaseModel):
    trainee_code: str
    timeline: list


class TraineeDetail(BaseModel):
    trainee: TraineeResponse
    attendance_percentage: Optional[float] = None
    assessment_score: Optional[float] = None
    certifications: list
    employment: Optional[dict] = None
    employer_feedback: Optional[dict] = None
    retention: Optional[dict] = None
    skill_alignment: Optional[dict] = None
