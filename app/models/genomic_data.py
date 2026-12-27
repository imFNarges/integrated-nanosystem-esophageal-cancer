from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String, Text, JSON, func
from sqlalchemy.orm import relationship
from app.core.database import Base

class GenomicData(Base):
    __tablename__ = "genomic_data"
    genomic_id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(64), ForeignKey("patients.patient_id", ondelete="CASCADE"), nullable=False, index=True)
    cancer_type = Column(String(128)); mutations = Column(JSON); copy_number_variations = Column(JSON); gene_expression = Column(JSON)
    pdl1_status = Column(String(64)); pdl1_percentage = Column(Float); msi_status = Column(String(64))
    sequencing_platform = Column(String(128)); coverage_depth = Column(Float); sequencing_date = Column(Date); test_date = Column(Date)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    patient = relationship("Patient", back_populates="genomic_data")
