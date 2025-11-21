from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base

class DiseaseDoc(Base):
    __tablename__ = "disease_docs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    content = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class PatientRecord(Base):
    __tablename__ = "patient_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Storing input details as JSON to be flexible
    input_symptoms = Column(JSON) 
    
    # The raw output from the LLM
    llm_output_json = Column(JSON)
    
    # Metadata about retrieved docs (ids, titles, scores)
    retrieved_docs = Column(JSON)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", backref="patient_records")
