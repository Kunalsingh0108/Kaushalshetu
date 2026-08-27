from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.base import Base


class Programme(Base):
    __tablename__ = "programmes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    sector = Column(String(100), nullable=True)
    provider_id = Column(Integer, ForeignKey("organisations.id"), nullable=True)
    duration_weeks = Column(Integer, nullable=True)
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    provider = relationship("Organisation", back_populates="programmes")
    trainees = relationship("Trainee", back_populates="programme")
    programme_skills = relationship("ProgrammeSkill", back_populates="programme")
    programme_districts = relationship("ProgrammeDistrict", back_populates="programme")


# Association table for programme-district many-to-many
from sqlalchemy import Table, Column as SAcol, Integer as SAInt, ForeignKey as SAFK

programme_district = Table(
    "programme_districts",
    Base.metadata,
    SAcol("id", SAInt, primary_key=True),
    SAcol("programme_id", SAInt, SAFK("programmes.id")),
    SAcol("district_id", SAInt, SAFK("districts.id")),
)


class ProgrammeDistrict(Base):
    __tablename__ = "programme_district_links"

    id = Column(Integer, primary_key=True, index=True)
    programme_id = Column(Integer, ForeignKey("programmes.id"), nullable=False)
    district_id = Column(Integer, ForeignKey("districts.id"), nullable=False)

    programme = relationship("Programme", back_populates="programme_districts")
    district = relationship("District", back_populates="programmes_districts")
