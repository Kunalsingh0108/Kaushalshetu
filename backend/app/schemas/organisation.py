from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class DistrictBase(BaseModel):
    name: str
    state: str = "Maharashtra"
    code: str


class DistrictCreate(DistrictBase):
    pass


class DistrictResponse(DistrictBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: Optional[datetime] = None


class OrganisationBase(BaseModel):
    name: str
    org_type: str


class OrganisationCreate(OrganisationBase):
    pass


class OrganisationResponse(OrganisationBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: Optional[datetime] = None


class ProgrammeBase(BaseModel):
    name: str
    description: Optional[str] = None
    sector: Optional[str] = None
    provider_id: Optional[int] = None
    duration_weeks: Optional[int] = None


class ProgrammeCreate(ProgrammeBase):
    pass


class ProgrammeResponse(ProgrammeBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: Optional[datetime] = None
    provider: Optional[OrganisationResponse] = None
