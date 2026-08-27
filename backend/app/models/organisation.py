from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.base import Base


class Organisation(Base):
    __tablename__ = "organisations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    org_type = Column(String(50), nullable=False)  # PROVIDER, EMPLOYER
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    users = relationship("User", back_populates="organisation", foreign_keys="User.organisation_id")
    programmes = relationship("Programme", back_populates="provider")
    employment = relationship("Employment", back_populates="employer")
    employer_feedbacks = relationship("EmployerFeedback", back_populates="employer")
