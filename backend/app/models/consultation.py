from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base

class Consultation(Base):
    __tablename__ = "consultations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Patient information
    patient_name = Column(String, nullable=False)
    patient_age = Column(Integer, nullable=False)
    patient_gender = Column(String, nullable=False)
    
    # Medical information
    chief_problem = Column(Text, nullable=False)
    symptoms = Column(Text)
    
    # Diagnosis results
    diagnosis = Column(String, nullable=False)
    confidence = Column(String, nullable=False)
    severity = Column(String, nullable=False)  # mild, moderate, severe
    speciality = Column(String)
    
    # Additional details
    recommendations = Column(JSON)  # List of recommendations
    other_conditions = Column(JSON)  # List of other possible conditions
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationship
    user = relationship("User", back_populates="consultations")
