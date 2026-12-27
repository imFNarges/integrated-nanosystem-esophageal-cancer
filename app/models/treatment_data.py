from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship
from app.core.database import Base

class TreatmentData(Base):
    __tablename__ = "treatment_data"
    treatment_id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(64), ForeignKey("patients.patient_id", ondelete="CASCADE"), nullable=False, index=True)
    treatments = Column(Text); treatment_type = Column(String(128)); treatment_details = Column(Text)
    treatment_date = Column(Date); treatment_start_date = Column(Date); treatment_end_date = Column(Date)
    best_response = Column(String(128)); response = Column(String(128)); response_date = Column(Date); diagnosis_date = Column(Date)
    survival_days = Column(Integer); vital_status = Column(String(64)); death_date = Column(Date); cause_of_death = Column(Text)
    treatment_complications = Column(Boolean, default=False); complication_details = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    patient = relationship("Patient", back_populates="treatment_data")
