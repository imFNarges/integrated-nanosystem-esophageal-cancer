from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship
from app.core.database import Base

class LabResult(Base):
    __tablename__ = "lab_results"
    test_id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(64), ForeignKey("patients.patient_id", ondelete="CASCADE"), nullable=False, index=True)
    test_type = Column(String(128)); test_date = Column(Date, index=True)
    hemoglobin = Column(Float); wbc_count = Column(Float); platelet_count = Column(Float); creatinine = Column(Float)
    sodium = Column(Float); potassium = Column(Float); ast = Column(Float); alt = Column(Float); alkaline_phosphatase = Column(Float)
    cea = Column(Float); ca19_9 = Column(Float); crp = Column(Float); albumin = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    patient = relationship("Patient", back_populates="lab_results")
