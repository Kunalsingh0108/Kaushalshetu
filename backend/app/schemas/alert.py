from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class AlertResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    severity: str
    alert_type: str
    title: str
    description: Optional[str] = None
    programme_id: Optional[int] = None
    district_id: Optional[int] = None
    metric_value: Optional[str] = None
    metric_label: Optional[str] = None
    is_read: int = 0
    created_at: Optional[datetime] = None
    programme_name: Optional[str] = None
    district_name: Optional[str] = None


class RecommendationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    priority: str
    title: str
    problem: Optional[str] = None
    evidence: Optional[str] = None
    recommendation: Optional[str] = None
    impact: Optional[str] = None
    programme_id: Optional[int] = None
    district_id: Optional[int] = None
    skill_id: Optional[int] = None
    is_read: int = 0
    created_at: Optional[datetime] = None
    programme_name: Optional[str] = None
    district_name: Optional[str] = None
    skill_name: Optional[str] = None
