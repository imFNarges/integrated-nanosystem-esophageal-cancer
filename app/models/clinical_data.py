from sqlalchemy import Boolean, Column, Date, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship
from app.core.database import Base

class ClinicalData(Base):
    __tablename__ = "clinical_data"
    record_id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(64), ForeignKey("patients.patient_id", ondelete="CASCADE"), nullable=False, index=True)
    height_cm = Column(Float); weight_kg = Column(Float); bmi = Column(Float)
    systolic_bp = Column(Float); diastolic_bp = Column(Float); heart_rate = Column(Float); respiratory_rate = Column(Float)
    tumor_location = Column(String(128)); tumor_length_cm = Column(Float)
    t_stage = Column(String(16)); n_stage = Column(String(16)); m_stage = Column(String(16)); histological_grade = Column(String(64))
    lymphovascular_invasion = Column(Boolean); perineural_invasion = Column(Boolean)
    symptoms = Column(Text); risk_factors = Column(Text); diagnosis = Column(Text); clinical_notes = Column(Text)
    examination_date = Column(Date); record_date = Column(Date); created_at = Column(DateTime(timezone=True), server_default=func.now())
    patient = relationship("Patient", back_populates="clinical_data")
