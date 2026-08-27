from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Date
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.base import Base


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    trainee_id = Column(Integer, ForeignKey("trainees.id"), nullable=False)
    date = Column(Date, nullable=False)
    status = Column(String(20), nullable=False)  # PRESENT, ABSENT, HALF_DAY
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    trainee = relationship("Trainee", back_populates="attendance_records")


class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, index=True)
    trainee_id = Column(Integer, ForeignKey("trainees.id"), nullable=False)
    assessment_name = Column(String(255), nullable=False)
    score = Column(Float, nullable=False)
    max_score = Column(Float, default=100)
    assessment_date = Column(Date, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    trainee = relationship("Trainee", back_populates="assessment_records")


class Certification(Base):
    __tablename__ = "certifications"

    id = Column(Integer, primary_key=True, index=True)
    trainee_id = Column(Integer, ForeignKey("trainees.id"), nullable=False)
    certification_name = Column(String(255), nullable=False)
    issued_date = Column(Date, nullable=True)
    status = Column(String(50), default="PENDING")  # PENDING, ISSUED, EXPIRED
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    trainee = relationship("Trainee", back_populates="certifications")
