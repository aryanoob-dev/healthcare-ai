"""
Image diagnosis API routes
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.api import deps
from app.db.session import get_db
from app.models.user import User
from typing import Optional
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/analyze-xray")
async def analyze_xray(
    file: UploadFile = File(...),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Analyze chest X-ray image using CNN model.
    
    Supports: Pneumonia, COVID-19, Tuberculosis, Lung Cancer detection
    """
    try:
        # Read image bytes
        image_bytes = await file.read()
        
        # Validate image
        if len(image_bytes) == 0:
            raise HTTPException(status_code=400, detail="Empty image file")
        
        # Analyze using ML model
        from app.ml.image_analyzer import get_image_analyzer
        analyzer = get_image_analyzer()
        
        if not analyzer.is_loaded:
            raise HTTPException(
                status_code=503,
                detail="Image analysis model not available"
            )
        
        result = analyzer.analyze_xray(image_bytes)
        
        if 'error' in result:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing X-ray: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze-ct")
async def analyze_ct_scan(
    file: UploadFile = File(...),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Analyze CT scan image using CNN model.
    
    Supports: Lung nodule, Pulmonary embolism, COPD detection
    """
    try:
        # Read image bytes
        image_bytes = await file.read()
        
        # Validate image
        if len(image_bytes) == 0:
            raise HTTPException(status_code=400, detail="Empty image file")
        
        # Analyze using ML model
        from app.ml.image_analyzer import get_image_analyzer
        analyzer = get_image_analyzer()
        
        if not analyzer.is_loaded:
            raise HTTPException(
                status_code=503,
                detail="Image analysis model not available"
            )
        
        result = analyzer.analyze_ct_scan(image_bytes)
        
        if 'error' in result:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing CT scan: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/supported-modalities")
async def get_supported_modalities():
    """
    Get list of supported medical imaging modalities.
    """
    return {
        "modalities": [
            {
                "name": "Chest X-ray",
                "endpoint": "/api/v1/image/analyze-xray",
                "supported_findings": [
                    "Normal",
                    "Pneumonia",
                    "COVID-19",
                    "Tuberculosis",
                    "Lung Cancer",
                    "Pneumothorax",
                    "Pleural Effusion",
                    "Cardiomegaly"
                ]
            },
            {
                "name": "CT Scan",
                "endpoint": "/api/v1/image/analyze-ct",
                "supported_findings": [
                    "Normal",
                    "Lung Nodule",
                    "Pulmonary Embolism",
                    "Pneumonia",
                    "COPD",
                    "Emphysema",
                    "Fibrosis"
                ]
            }
        ]
    }
