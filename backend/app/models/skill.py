from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.base import Base


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False)
    category = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    aliases = relationship("SkillAlias", back_populates="skill")
    programme_skills = relationship("ProgrammeSkill", back_populates="skill")
    job_skills = relationship("JobSkill", back_populates="skill")
    labour_demands = relationship("LabourMarketDemand", back_populates="skill")
    skill_gaps = relationship("SkillGapAnalysis", back_populates="skill")


class SkillAlias(Base):
    __tablename__ = "skill_aliases"

    id = Column(Integer, primary_key=True, index=True)
    skill_id = Column(Integer, ForeignKey("skills.id"), nullable=False)
    alias = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    skill = relationship("Skill", back_populates="aliases")


class ProgrammeSkill(Base):
    __tablename__ = "programme_skills"

    id = Column(Integer, primary_key=True, index=True)
    programme_id = Column(Integer, ForeignKey("programmes.id"), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id"), nullable=False)
    coverage_score = Column(Float, nullable=True)  # 0-100
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    programme = relationship("Programme", back_populates="programme_skills")
    skill = relationship("Skill", back_populates="programme_skills")


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    industry = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    salary_band = Column(String(50), nullable=True)
    location = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    job_skills = relationship("JobSkill", back_populates="job")
    employment_records = relationship("Employment", back_populates="job")


class JobSkill(Base):
    __tablename__ = "job_skills"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id"), nullable=False)
    importance = Column(Float, nullable=True)  # 0-100
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    job = relationship("Job", back_populates="job_skills")
    skill = relationship("Skill", back_populates="job_skills")


class LabourMarketDemand(Base):
    __tablename__ = "labour_market_demand"

    id = Column(Integer, primary_key=True, index=True)
    district_id = Column(Integer, ForeignKey("districts.id"), nullable=True)
    industry = Column(String(100), nullable=True)
    job_role = Column(String(255), nullable=True)
    skill_id = Column(Integer, ForeignKey("skills.id"), nullable=False)
    demand_score = Column(Float, nullable=True)  # 0-100
    demand_level = Column(String(20), nullable=True)  # LOW, MEDIUM, HIGH, CRITICAL
    time_period = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    skill = relationship("Skill", back_populates="labour_demands")
    district = relationship("District")


class SkillGapAnalysis(Base):
    __tablename__ = "skill_gap_analysis"

    id = Column(Integer, primary_key=True, index=True)
    skill_id = Column(Integer, ForeignKey("skills.id"), nullable=False)
    programme_id = Column(Integer, ForeignKey("programmes.id"), nullable=True)
    district_id = Column(Integer, ForeignKey("districts.id"), nullable=True)
    training_coverage = Column(Float, nullable=True)
    job_demand = Column(Float, nullable=True)
    employer_demand = Column(Float, nullable=True)
    market_demand = Column(Float, nullable=True)
    gap_score = Column(Float, nullable=True)
    gap_level = Column(String(20), nullable=True)  # LOW, MEDIUM, HIGH
    calculated_at = Column(DateTime(timezone=True), server_default=func.now())

    skill = relationship("Skill", back_populates="skill_gaps")
    programme = relationship("Programme")
    district = relationship("District")
