from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Date, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.base import Base


class FeedbackRequest(Base):
    __tablename__ = "feedback_requests"

    id = Column(Integer, primary_key=True, index=True)
    trainee_id = Column(Integer, ForeignKey("trainees.id"), nullable=False)
    employer_id = Column(Integer, ForeignKey("organisations.id"), nullable=False)
    trainer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    feedback_type = Column(String(50), nullable=False)  # INITIAL, 30_DAY, 90_DAY, 180_DAY, 365_DAY
    status = Column(String(50), default="PENDING")  # PENDING, COMPLETED, EXPIRED, CANCELLED
    requested_at = Column(DateTime(timezone=True), server_default=func.now())
    due_date = Column(Date, nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    trainee = relationship("Trainee", foreign_keys=[trainee_id])
    employer = relationship("Organisation", foreign_keys=[employer_id])
    trainer = relationship("User", foreign_keys=[trainer_id])
    feedback = relationship("EmployerFeedbackV2", back_populates="feedback_request", uselist=False)


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    type = Column(String(50), nullable=False)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=True)
    reference_id = Column(Integer, nullable=True)
    reference_type = Column(String(100), nullable=True)
    is_read = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", foreign_keys=[user_id])


class EmployerFeedbackV2(Base):
    __tablename__ = "employer_feedback_v2"

    id = Column(Integer, primary_key=True, index=True)
    feedback_request_id = Column(Integer, ForeignKey("feedback_requests.id"), nullable=True)
    trainee_id = Column(Integer, ForeignKey("trainees.id"), nullable=False)
    employer_id = Column(Integer, ForeignKey("organisations.id"), nullable=False)
    employment_id = Column(Integer, ForeignKey("employment.id"), nullable=True)
    
    # Skill ratings (1-5)
    technical_rating = Column(Integer, nullable=True)
    communication_rating = Column(Integer, nullable=True)
    problem_solving_rating = Column(Integer, nullable=True)
    work_readiness_rating = Column(Integer, nullable=True)
    professionalism_rating = Column(Integer, nullable=True)
    adaptability_rating = Column(Integer, nullable=True)
    
    # Training ratings (1-5)
    training_relevance_rating = Column(Integer, nullable=True)
    job_preparation_rating = Column(Integer, nullable=True)
    technical_relevance_rating = Column(Integer, nullable=True)
    industry_alignment_rating = Column(Integer, nullable=True)
    
    comments = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    feedback_request = relationship("FeedbackRequest", back_populates="feedback")
    trainee = relationship("Trainee")
    employer = relationship("Organisation")
    employment = relationship("Employment")
    skills = relationship("EmployerFeedbackSkill", back_populates="feedback")


class EmployerFeedbackSkill(Base):
    __tablename__ = "employer_feedback_skills"

    id = Column(Integer, primary_key=True, index=True)
    feedback_id = Column(Integer, ForeignKey("employer_feedback_v2.id"), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id"), nullable=False)
    skill_type = Column(String(50), nullable=False)  # USED, MISSING, NEEDS_IMPROVEMENT
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    feedback = relationship("EmployerFeedbackV2", back_populates="skills")
    skill = relationship("Skill")


class CourseRating(Base):
    __tablename__ = "course_ratings"

    id = Column(Integer, primary_key=True, index=True)
    programme_id = Column(Integer, ForeignKey("programmes.id"), nullable=False)
    employer_id = Column(Integer, ForeignKey("organisations.id"), nullable=False)
    trainee_id = Column(Integer, ForeignKey("trainees.id"), nullable=True)
    feedback_request_id = Column(Integer, ForeignKey("feedback_requests.id"), nullable=True)
    course_relevance = Column(Integer, nullable=True)
    job_preparation = Column(Integer, nullable=True)
    technical_relevance = Column(Integer, nullable=True)
    industry_alignment = Column(Integer, nullable=True)
    recommendation_score = Column(Integer, nullable=True)
    comments = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    programme = relationship("Programme")
    employer = relationship("Organisation")
    trainee = relationship("Trainee")
