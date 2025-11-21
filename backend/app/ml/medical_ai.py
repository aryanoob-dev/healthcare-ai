"""
Medical AI Module using BioBERT Embeddings
This module uses pre-trained medical language models for intelligent symptom matching
"""
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from typing import List, Dict, Tuple
import logging

logger = logging.getLogger(__name__)

class MedicalAI:
    """
    Medical AI using BioBERT embeddings for semantic symptom matching.
    Pre-trained on PubMed abstracts and clinical notes.
    """
    
    def __init__(self, model_name: str = "pritamdeka/BioBERT-mnli-snli-scinli-scitail-mednli-stsb"):
        """
        Initialize Medical AI with BioBERT model.
        This model is pre-trained on medical literature and clinical data.
        
        Args:
            model_name: HuggingFace model identifier for medical embeddings
        """
        logger.info(f"Loading medical AI model: {model_name}")
        try:
            self.model = SentenceTransformer(model_name)
            self.is_loaded = True
            logger.info("Medical AI model loaded successfully")
        except Exception as e:
            logger.warning(f"Could not load medical AI model: {e}. Falling back to pattern matching.")
            self.model = None
            self.is_loaded = False
    
    def encode_symptoms(self, symptoms: List[str]) -> np.ndarray:
        """
        Convert symptoms to medical embeddings using BioBERT.
        
        Args:
            symptoms: List of symptom descriptions
            
        Returns:
            Numpy array of embeddings
        """
        if not self.is_loaded:
            return None
        
        try:
            embeddings = self.model.encode(symptoms, convert_to_numpy=True)
            return embeddings
        except Exception as e:
            logger.error(f"Error encoding symptoms: {e}")
            return None
    
    def calculate_similarity(self, patient_text: str, disease_symptoms: List[str]) -> float:
        """
        Calculate semantic similarity between patient description and disease symptoms.
        Uses cosine similarity on BioBERT embeddings.
        
        Args:
            patient_text: Patient's symptom description
            disease_symptoms: List of known symptoms for a disease
            
        Returns:
            Similarity score (0-1)
        """
        if not self.is_loaded:
            return 0.0
        
        try:
            # Encode patient text
            patient_embedding = self.model.encode([patient_text], convert_to_numpy=True)
            
            # Encode disease symptoms
            disease_embeddings = self.model.encode(disease_symptoms, convert_to_numpy=True)
            
            # Calculate maximum similarity across all symptoms
            similarities = cosine_similarity(patient_embedding, disease_embeddings)[0]
            max_similarity = float(np.max(similarities))
            
            return max_similarity
        except Exception as e:
            logger.error(f"Error calculating similarity: {e}")
            return 0.0
    
    def rank_diseases(self, patient_text: str, disease_database: Dict) -> List[Tuple[str, float]]:
        """
        Rank diseases by semantic similarity to patient symptoms.
        
        Args:
            patient_text: Patient's symptom description
            disease_database: Dictionary of diseases with symptoms
            
        Returns:
            List of (disease_name, similarity_score) tuples, sorted by score
        """
        if not self.is_loaded:
            return []
        
        disease_scores = []
        
        for disease_name, disease_info in disease_database.items():
            symptoms = disease_info.get('symptoms', [])
            if not symptoms:
                continue
            
            similarity = self.calculate_similarity(patient_text, symptoms)
            disease_scores.append((disease_name, similarity))
        
        # Sort by similarity score (descending)
        disease_scores.sort(key=lambda x: x[1], reverse=True)
        
        return disease_scores
    
    def get_confidence_score(self, similarity: float) -> Tuple[str, int]:
        """
        Convert similarity score to confidence category and percentage.
        
        Args:
            similarity: Cosine similarity score (0-1)
            
        Returns:
            Tuple of (category, percentage)
        """
        # Scale similarity to percentage
        percentage = int(similarity * 100)
        
        if percentage >= 85:
            category = "Very High"
        elif percentage >= 75:
            category = "High"
        elif percentage >= 60:
            category = "Medium"
        elif percentage >= 45:
            category = "Low"
        else:
            category = "Very Low"
        
        return category, percentage


# Global instance (lazy loaded)
_medical_ai_instance = None

def get_medical_ai() -> MedicalAI:
    """
    Get or create the global Medical AI instance.
    Singleton pattern for efficient model loading.
    """
    global _medical_ai_instance
    if _medical_ai_instance is None:
        _medical_ai_instance = MedicalAI()
    return _medical_ai_instance
