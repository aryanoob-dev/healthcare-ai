from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

class DiagnosisRequest(BaseModel):
    name: str
    age: int
    gender: str
    chief_problem: str
    symptoms: str

class DiagnosisItem(BaseModel):
    name: str
    confidence_percent: int
    confidence_category: str
    rationale: str
    referenced_document_ids: List[str]

class DiagnosisResponse(BaseModel):
    diagnosis: str
    confidence: str
    description: str
    severity: str
    speciality: str
    recommendations: List[str]
    other_conditions: List[str]
    when_to_seek_help: str

class ConsultationHistory(BaseModel):
    id: int
    date: str
    problem: str
    diagnosis: str
    confidence: str
    severity: str
    
    class Config:
        from_attributes = True

class ConsultationDetail(BaseModel):
    id: int
    patient_name: str
    patient_age: int
    patient_gender: str
    chief_problem: str
    symptoms: Optional[str]
    diagnosis: str
    confidence: str
    severity: str
    speciality: Optional[str]
    recommendations: Optional[List[str]]
    other_conditions: Optional[List[str]]
    created_at: datetime
    
    class Config:
        from_attributes = True
