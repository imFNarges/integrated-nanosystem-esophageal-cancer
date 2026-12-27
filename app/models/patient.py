from sqlalchemy import Boolean, Column, DateTime, Integer, String, func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Patient(Base):
    __tablename__ = "patients"
    patient_id = Column(String(64), primary_key=True, index=True)
    age = Column(Integer, nullable=False, default=0)
    gender = Column(String(32), nullable=False, default="unknown")
    ethnicity = Column(String(128))
    has_cancer = Column(Boolean, nullable=False, default=False, index=True)
    cancer_type = Column(String(128), index=True)
    cancer_subtype = Column(String(128))
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
    clinical_data = relationship("ClinicalData", back_populates="patient", cascade="all, delete-orphan", passive_deletes=True)
    genomic_data = relationship("GenomicData", back_populates="patient", cascade="all, delete-orphan", passive_deletes=True)
    imaging_data = relationship("ImagingData", back_populates="patient", cascade="all, delete-orphan", passive_deletes=True)
    treatment_data = relationship("TreatmentData", back_populates="patient", cascade="all, delete-orphan", passive_deletes=True)
    lab_results = relationship("LabResult", back_populates="patient", cascade="all, delete-orphan", passive_deletes=True)
    quality_of_life = relationship("QualityOfLife", back_populates="patient", cascade="all, delete-orphan", passive_deletes=True)
