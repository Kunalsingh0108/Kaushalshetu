from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Date, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.base import Base


class Employment(Base):
    __tablename__ = "employment"

    id = Column(Integer, primary_key=True, index=True)
    trainee_id = Column(Integer, ForeignKey("trainees.id"), nullable=False)
    employer_id = Column(Integer, ForeignKey("organisations.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=True)
    job_role = Column(String(255), nullable=True)
    joining_date = Column(Date, nullable=True)
    employment_type = Column(String(50), nullable=True)  # FULL_TIME, PART_TIME, CONTRACT, INTERN
    salary_band = Column(String(50), nullable=True)
    location = Column(String(255), nullable=True)
    employment_status = Column(String(50), default="ACTIVE")  # ACTIVE, LEFT, TERMINATED
    verification_status = Column(String(50), default="PENDING")  # PENDING, VERIFIED, REJECTED
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    trainee = relationship("Trainee", back_populates="employments")
    employer = relationship("Organisation", back_populates="employment")
    job = relationship("Job", back_populates="employment_records")
    employer_feedbacks = relationship("EmployerFeedback", back_populates="employment")
    followups = relationship("EmploymentFollowup", back_populates="employment")


class EmploymentFollowup(Base):
    __tablename__ = "employment_followups"

    id = Column(Integer, primary_key=True, index=True)
    trainee_id = Column(Integer, ForeignKey("trainees.id"), nullable=False)
    employment_id = Column(Integer, ForeignKey("employment.id"), nullable=False)
    followup_type = Column(String(50), nullable=False)  # 30DAY, 90DAY, 180DAY, 365DAY
    followup_date = Column(Date, nullable=False)
    is_retained = Column(Integer, nullable=True)  # 1=retained, 0=not retained
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    trainee = relationship("Trainee", back_populates="employment_followups")
    employment = relationship("Employment", back_populates="followups")


class EmployerFeedback(Base):
    __tablename__ = "employer_feedback"

    id = Column(Integer, primary_key=True, index=True)
    trainee_id = Column(Integer, ForeignKey("trainees.id"), nullable=False)
    employer_id = Column(Integer, ForeignKey("organisations.id"), nullable=False)
    employment_id = Column(Integer, ForeignKey("employment.id"), nullable=True)
    technical_skill_rating = Column(Float, nullable=True)
    communication_rating = Column(Float, nullable=True)
    problem_solving_rating = Column(Float, nullable=True)
    work_readiness_rating = Column(Float, nullable=True)
    training_relevance = Column(Float, nullable=True)
    skills_used = Column(Text, nullable=True)  # JSON array as text
    missing_skills = Column(Text, nullable=True)  # JSON array as text
    comments = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    trainee = relationship("Trainee", back_populates="employer_feedbacks")
    employer = relationship("Organisation", back_populates="employer_feedbacks")
    employment = relationship("Employment", back_populates="employer_feedbacks")
