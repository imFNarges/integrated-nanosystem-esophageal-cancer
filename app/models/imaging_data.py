from sqlalchemy import Boolean, Column, Date, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship
from app.core.database import Base

class ImagingData(Base):
    __tablename__ = "imaging_data"
    image_id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(64), ForeignKey("patients.patient_id", ondelete="CASCADE"), nullable=False, index=True)
    imaging_modality = Column(String(64), nullable=False, index=True)
    findings = Column(Text); impression = Column(Text); tumor_length_cm = Column(Float); wall_thickness_cm = Column(Float)
    lymph_nodes_positive = Column(Integer, default=0); contrast_used = Column(Boolean, default=False); radiologist_id = Column(String(128))
    imaging_date = Column(Date, index=True); image_path = Column(String(1024)); image_url = Column(String(2048)); report_path = Column(String(1024))
    data_source = Column(String(128)); collected_at = Column(DateTime(timezone=True)); generation_method = Column(String(128))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    patient = relationship("Patient", back_populates="imaging_data")
