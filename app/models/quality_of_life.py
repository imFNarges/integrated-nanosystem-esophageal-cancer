from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship
from app.core.database import Base

class QualityOfLife(Base):
    __tablename__ = "quality_of_life"
    assessment_id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(64), ForeignKey("patients.patient_id", ondelete="CASCADE"), nullable=False, index=True)
    questionnaire = Column(String(128)); assessment_date = Column(Date, index=True); assessment_number = Column(Integer)
    global_health_score = Column(Float); physical_functioning = Column(Float); emotional_functioning = Column(Float); social_functioning = Column(Float)
    fatigue_score = Column(Float); pain_score = Column(Float); dysphagia_score = Column(Float); reflux_score = Column(Float)
    score = Column(Float); notes = Column(Text); created_at = Column(DateTime(timezone=True), server_default=func.now())
    patient = relationship("Patient", back_populates="quality_of_life")
