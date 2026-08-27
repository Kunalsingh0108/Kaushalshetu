from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.base import Base


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    severity = Column(String(20), nullable=False)  # CRITICAL, ATTENTION, MONITOR, POSITIVE
    alert_type = Column(String(50), nullable=False)  # LOW_PLACEMENT, LOW_RETENTION, HIGH_SKILL_GAP, etc.
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    programme_id = Column(Integer, ForeignKey("programmes.id"), nullable=True)
    district_id = Column(Integer, ForeignKey("districts.id"), nullable=True)
    metric_value = Column(String(50), nullable=True)
    metric_label = Column(String(100), nullable=True)
    is_read = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    programme = relationship("Programme")
    district = relationship("District")


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    priority = Column(String(20), nullable=False)  # HIGH, MEDIUM, LOW
    title = Column(String(500), nullable=False)
    problem = Column(Text, nullable=True)
    evidence = Column(Text, nullable=True)
    recommendation = Column(Text, nullable=True)
    impact = Column(Text, nullable=True)
    programme_id = Column(Integer, ForeignKey("programmes.id"), nullable=True)
    district_id = Column(Integer, ForeignKey("districts.id"), nullable=True)
    skill_id = Column(Integer, ForeignKey("skills.id"), nullable=True)
    is_read = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    programme = relationship("Programme")
    district = relationship("District")
    skill = relationship("Skill")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    entity_type = Column(String(100), nullable=True)
    entity_id = Column(Integer, nullable=True)
    details = Column(Text, nullable=True)
    ip_address = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User")
