from pydantic import BaseModel
from typing import Optional


class FeedbackRequestCreate(BaseModel):
    trainee_id: int
    employer_id: int
    feedback_type: str
    due_date: Optional[str] = None
    notes: Optional[str] = None


class FeedbackSubmission(BaseModel):
    technical_rating: Optional[int] = None
    communication_rating: Optional[int] = None
    problem_solving_rating: Optional[int] = None
    work_readiness_rating: Optional[int] = None
    professionalism_rating: Optional[int] = None
    adaptability_rating: Optional[int] = None
    training_relevance_rating: Optional[int] = None
    job_preparation_rating: Optional[int] = None
    technical_relevance_rating: Optional[int] = None
    industry_alignment_rating: Optional[int] = None
    skills_used: Optional[list[int]] = None
    missing_skills: Optional[list[int]] = None
    comments: Optional[str] = None
