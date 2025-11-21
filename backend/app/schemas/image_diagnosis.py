"""
Image diagnosis schemas
"""
from pydantic import BaseModel
from typing import List, Optional


class ImageDiagnosisResponse(BaseModel):
    """Response for image-based diagnosis"""
    diagnosis: str
    confidence: str
    all_findings: List[dict]
    modality: str  # 'Chest X-ray' or 'CT Scan'
    recommendations: List[str]
    severity: str
    when_to_seek_help: str
    
    class Config:
        from_attributes = True


class ImageUploadResponse(BaseModel):
    """Response after image upload"""
    message: str
    image_id: str
    filename: str
