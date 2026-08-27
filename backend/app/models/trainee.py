from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Date
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.base import Base


class Trainee(Base):
    __tablename__ = "trainees"

    id = Column(Integer, primary_key=True, index=True)
    trainee_code = Column(String(50), unique=True, index=True, nullable=False)
    district_id = Column(Integer, ForeignKey("districts.id"), nullable=False)
    education_level = Column(String(100), nullable=True)
    age_group = Column(String(50), nullable=True)
    gender = Column(String(20), nullable=True)
    programme_id = Column(Integer, ForeignKey("programmes.id"), nullable=False)
    provider_id = Column(Integer, ForeignKey("organisations.id"), nullable=False)
    cohort = Column(String(100), nullable=True)
    status = Column(String(50), default="ENROLLED")  # ENROLLED, TRAINING, COMPLETED, CERTIFIED, EMPLOYED, SEARCHING
    enrolled_date = Column(Date, nullable=True)
    training_start_date = Column(Date, nullable=True)
    training_end_date = Column(Date, nullable=True)
    completion_date = Column(Date, nullable=True)
    certification_date = Column(Date, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    district = relationship("District", back_populates="trainees")
    programme = relationship("Programme", back_populates="trainees")
    provider = relationship("Organisation", foreign_keys=[provider_id])
    attendance_records = relationship("Attendance", back_populates="trainee")
    assessment_records = relationship("Assessment", back_populates="trainee")
    certifications = relationship("Certification", back_populates="trainee")
    employments = relationship("Employment", back_populates="trainee")
    employer_feedbacks = relationship("EmployerFeedback", back_populates="trainee")
    employment_followups = relationship("EmploymentFollowup", back_populates="trainee")
