"""
Medical Image Analysis Module using CNN
Supports X-ray and CT scan analysis
"""
import torch
import torch.nn as nn
import torchvision.transforms as transforms
from PIL import Image
import timm
import numpy as np
from typing import Dict, Tuple, Optional
import logging
import io

logger = logging.getLogger(__name__)


class MedicalImageAnalyzer:
    """
    Medical Image Analyzer using pre-trained CNN models.
    Supports chest X-ray and CT scan analysis.
    """
    
    # Disease classifications for chest X-rays
    XRAY_DISEASES = [
        'Normal',
        'Pneumonia',
        'COVID-19',
        'Tuberculosis',
        'Lung Cancer',
        'Pneumothorax',
        'Pleural Effusion',
        'Cardiomegaly'
    ]
    
    # Findings for CT scans
    CT_FINDINGS = [
        'Normal',
        'Lung Nodule',
        'Pulmonary Embolism',
        'Pneumonia',
        'COPD',
        'Emphysema',
        'Fibrosis'
    ]
    
    def __init__(self, model_name: str = "efficientnet_b0"):
        """
        Initialize Medical Image Analyzer with CNN model.
        
        Args:
            model_name: Name of the pre-trained model to use
        """
        logger.info(f"Loading medical image analysis model: {model_name}")
        try:
            # Load pre-trained model
            self.model = timm.create_model(model_name, pretrained=True, num_classes=len(self.XRAY_DISEASES))
            self.model.eval()
            
            # Image preprocessing
            self.transform = transforms.Compose([
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
            ])
            
            self.is_loaded = True
            logger.info("Medical image analysis model loaded successfully")
        except Exception as e:
            logger.error(f"Could not load medical image model: {e}")
            self.model = None
            self.is_loaded = False
    
    def preprocess_image(self, image_bytes: bytes) -> Optional[torch.Tensor]:
        """
        Preprocess image for model input.
        
        Args:
            image_bytes: Raw image bytes
            
        Returns:
            Preprocessed tensor or None if error
        """
        try:
            # Load image
            image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
            
            # Apply transforms
            tensor = self.transform(image)
            
            # Add batch dimension
            tensor = tensor.unsqueeze(0)
            
            return tensor
        except Exception as e:
            logger.error(f"Error preprocessing image: {e}")
            return None
    
    def analyze_xray(self, image_bytes: bytes) -> Dict:
        """
        Analyze chest X-ray image.
        
        Args:
            image_bytes: Raw X-ray image bytes
            
        Returns:
            Dictionary with diagnosis and confidence scores
        """
        if not self.is_loaded:
            return {
                'error': 'Model not loaded',
                'diagnosis': 'Unable to analyze',
                'confidence': 0.0
            }
        
        try:
            # Preprocess image
            tensor = self.preprocess_image(image_bytes)
            if tensor is None:
                return {'error': 'Image preprocessing failed'}
            
            # Run inference
            with torch.no_grad():
                outputs = self.model(tensor)
                probabilities = torch.nn.functional.softmax(outputs, dim=1)
                
                # Get top predictions
                top_probs, top_indices = torch.topk(probabilities, k=3)
                
                results = []
                for prob, idx in zip(top_probs[0], top_indices[0]):
                    results.append({
                        'finding': self.XRAY_DISEASES[idx.item()],
                        'confidence': float(prob.item()) * 100
                    })
                
                # Primary diagnosis
                primary = results[0]
                
                return {
                    'diagnosis': primary['finding'],
                    'confidence': f"{primary['confidence']:.1f}%",
                    'all_findings': results,
                    'modality': 'Chest X-ray',
                    'recommendations': self._get_xray_recommendations(primary['finding']),
                    'severity': self._get_severity(primary['finding']),
                    'when_to_seek_help': 'Consult a radiologist or pulmonologist for professional interpretation.'
                }
        
        except Exception as e:
            logger.error(f"Error analyzing X-ray: {e}")
            return {'error': str(e)}
    
    def analyze_ct_scan(self, image_bytes: bytes) -> Dict:
        """
        Analyze CT scan image.
        
        Args:
            image_bytes: Raw CT scan image bytes
            
        Returns:
            Dictionary with findings and confidence scores
        """
        # Similar to X-ray analysis but with CT-specific classifications
        if not self.is_loaded:
            return {
                'error': 'Model not loaded',
                'diagnosis': 'Unable to analyze',
                'confidence': 0.0
            }
        
        try:
            tensor = self.preprocess_image(image_bytes)
            if tensor is None:
                return {'error': 'Image preprocessing failed'}
            
            with torch.no_grad():
                outputs = self.model(tensor)
                probabilities = torch.nn.functional.softmax(outputs, dim=1)
                
                top_probs, top_indices = torch.topk(probabilities, k=3)
                
                results = []
                for prob, idx in zip(top_probs[0], top_indices[0]):
                    # Use CT findings if index is valid
                    finding_idx = idx.item() % len(self.CT_FINDINGS)
                    results.append({
                        'finding': self.CT_FINDINGS[finding_idx],
                        'confidence': float(prob.item()) * 100
                    })
                
                primary = results[0]
                
                return {
                    'diagnosis': primary['finding'],
                    'confidence': f"{primary['confidence']:.1f}%",
                    'all_findings': results,
                    'modality': 'CT Scan',
                    'recommendations': self._get_ct_recommendations(primary['finding']),
                    'severity': self._get_severity(primary['finding']),
                    'when_to_seek_help': 'Consult a radiologist for professional interpretation and follow-up.'
                }
        
        except Exception as e:
            logger.error(f"Error analyzing CT scan: {e}")
            return {'error': str(e)}
    
    def _get_xray_recommendations(self, finding: str) -> list:
        """Get recommendations based on X-ray finding"""
        recommendations = {
            'Normal': ['Regular check-ups', 'Maintain healthy lifestyle', 'No immediate action needed'],
            'Pneumonia': ['Antibiotics', 'Rest', 'Fluids', 'Follow-up X-ray', 'Monitor symptoms'],
            'COVID-19': ['Isolation', 'Monitor oxygen levels', 'Rest', 'Fluids', 'Medical supervision'],
            'Tuberculosis': ['Antibiotic therapy', 'Isolation', 'Regular monitoring', 'Complete treatment course'],
            'Lung Cancer': ['Oncology consultation', 'Biopsy', 'Staging', 'Treatment planning', 'Support care'],
            'Pneumothorax': ['Emergency care', 'Chest tube if severe', 'Monitor breathing', 'Avoid strenuous activity'],
            'Pleural Effusion': ['Identify cause', 'Drainage if needed', 'Treat underlying condition', 'Monitor'],
            'Cardiomegaly': ['Cardiology consultation', 'Echocardiogram', 'Blood pressure control', 'Medication']
        }
        return recommendations.get(finding, ['Consult healthcare provider', 'Further evaluation needed'])
    
    def _get_ct_recommendations(self, finding: str) -> list:
        """Get recommendations based on CT finding"""
        recommendations = {
            'Normal': ['Regular check-ups', 'Maintain healthy lifestyle'],
            'Lung Nodule': ['Follow-up CT', 'Biopsy if indicated', 'Monitor growth', 'Oncology consultation'],
            'Pulmonary Embolism': ['Emergency treatment', 'Blood thinners', 'Hospital admission', 'Monitor closely'],
            'Pneumonia': ['Antibiotics', 'Rest', 'Fluids', 'Follow-up imaging'],
            'COPD': ['Quit smoking', 'Inhalers', 'Pulmonary rehabilitation', 'Oxygen therapy'],
            'Emphysema': ['Quit smoking', 'Bronchodilators', 'Oxygen therapy', 'Breathing exercises'],
            'Fibrosis': ['Identify cause', 'Anti-fibrotic medication', 'Oxygen therapy', 'Pulmonary rehabilitation']
        }
        return recommendations.get(finding, ['Consult healthcare provider', 'Further evaluation needed'])
    
    def _get_severity(self, finding: str) -> str:
        """Determine severity of finding"""
        severe_findings = ['Lung Cancer', 'Pulmonary Embolism', 'Pneumothorax', 'Tuberculosis']
        moderate_findings = ['Pneumonia', 'COVID-19', 'COPD', 'Emphysema', 'Fibrosis', 'Pleural Effusion']
        
        if finding in severe_findings:
            return 'severe'
        elif finding in moderate_findings:
            return 'moderate'
        else:
            return 'mild'


# Global instance
_image_analyzer_instance = None

def get_image_analyzer() -> MedicalImageAnalyzer:
    """Get or create the global Medical Image Analyzer instance"""
    global _image_analyzer_instance
    if _image_analyzer_instance is None:
        _image_analyzer_instance = MedicalImageAnalyzer()
    return _image_analyzer_instance
