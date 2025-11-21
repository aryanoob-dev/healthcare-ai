"""
Model evaluation and comparison script
"""
import sys
import os
# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from typing import Dict, List
import json
from app.api.routes.diagnosis import generate_diagnosis, DISEASE_DATABASE
from tests.test_dataset import get_test_dataset
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelEvaluator:
    """Evaluate and compare different models"""
    
    def __init__(self):
        self.test_dataset = get_test_dataset()
    
    def evaluate_pattern_matching(self) -> Dict:
        """Evaluate the pattern matching baseline"""
        logger.info("Evaluating pattern matching model...")
        
        correct = 0
        total = len(self.test_dataset)
        predictions = []
        
        for problem, symptoms, expected in self.test_dataset:
            result = generate_diagnosis(problem, symptoms)
            predicted = result['diagnosis']
            is_correct = (predicted == expected)
            
            if is_correct:
                correct += 1
            
            predictions.append({
                'problem': problem,
                'expected': expected,
                'predicted': predicted,
                'correct': is_correct,
                'confidence': result['confidence']
            })
        
        accuracy = (correct / total) * 100
        
        return {
            'model': 'Pattern Matching',
            'accuracy': accuracy,
            'correct': correct,
            'total': total,
            'predictions': predictions
        }
    
    def evaluate_biobert_ai(self) -> Dict:
        """Evaluate BioBERT AI model"""
        logger.info("Evaluating BioBERT AI model...")
        
        try:
            from app.ml.medical_ai import get_medical_ai
            medical_ai = get_medical_ai()
            
            if not medical_ai.is_loaded:
                logger.warning("BioBERT model not loaded")
                return {'error': 'Model not loaded'}
            
            correct = 0
            total = len(self.test_dataset)
            predictions = []
            
            for problem, symptoms, expected in self.test_dataset:
                combined_text = f"{problem} {symptoms}"
                disease_scores = medical_ai.rank_diseases(combined_text, DISEASE_DATABASE)
                
                if disease_scores:
                    predicted = disease_scores[0][0]
                    similarity = disease_scores[0][1]
                    is_correct = (predicted == expected)
                    
                    if is_correct:
                        correct += 1
                    
                    predictions.append({
                        'problem': problem,
                        'expected': expected,
                        'predicted': predicted,
                        'correct': is_correct,
                        'similarity': similarity
                    })
            
            accuracy = (correct / total) * 100
            
            return {
                'model': 'BioBERT AI',
                'accuracy': accuracy,
                'correct': correct,
                'total': total,
                'predictions': predictions
            }
        
        except Exception as e:
            logger.error(f"Error evaluating BioBERT: {e}")
            return {'error': str(e)}
    
    def calculate_metrics(self, predictions: List[Dict]) -> Dict:
        """Calculate precision, recall, F1 for each disease"""
        from collections import defaultdict
        
        metrics = defaultdict(lambda: {'tp': 0, 'fp': 0, 'fn': 0})
        
        for pred in predictions:
            expected = pred['expected']
            predicted = pred['predicted']
            
            if predicted == expected:
                metrics[expected]['tp'] += 1
            else:
                metrics[predicted]['fp'] += 1
                metrics[expected]['fn'] += 1
        
        results = {}
        for disease, counts in metrics.items():
            tp = counts['tp']
            fp = counts['fp']
            fn = counts['fn']
            
            precision = tp / (tp + fp) if (tp + fp) > 0 else 0
            recall = tp / (tp + fn) if (tp + fn) > 0 else 0
            f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
            
            results[disease] = {
                'precision': precision,
                'recall': recall,
                'f1': f1,
                'support': tp + fn
            }
        
        return results
    
    def compare_models(self) -> Dict:
        """Compare all available models"""
        logger.info("Comparing models...")
        
        results = {}
        
        # Evaluate pattern matching
        pm_results = self.evaluate_pattern_matching()
        results['pattern_matching'] = pm_results
        
        # Evaluate BioBERT
        biobert_results = self.evaluate_biobert_ai()
        if 'error' not in biobert_results:
            results['biobert'] = biobert_results
        
        # Calculate detailed metrics
        for model_name, model_results in results.items():
            if 'predictions' in model_results:
                metrics = self.calculate_metrics(model_results['predictions'])
                model_results['detailed_metrics'] = metrics
        
        return results
    
    def generate_report(self, results: Dict, output_file: str = "evaluation_report.json"):
        """Generate evaluation report"""
        logger.info(f"Generating evaluation report: {output_file}")
        
        # Save to JSON
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        # Print summary
        print("\n" + "="*60)
        print("MODEL EVALUATION REPORT")
        print("="*60)
        
        for model_name, model_results in results.items():
            if 'error' in model_results:
                print(f"\n{model_name.upper()}: ERROR - {model_results['error']}")
                continue
            
            print(f"\n{model_name.upper()}:")
            print(f"  Accuracy: {model_results['accuracy']:.2f}%")
            print(f"  Correct: {model_results['correct']}/{model_results['total']}")
            
            if 'detailed_metrics' in model_results:
                print(f"\n  Top Performing Diseases:")
                metrics = model_results['detailed_metrics']
                sorted_diseases = sorted(
                    metrics.items(),
                    key=lambda x: x[1]['f1'],
                    reverse=True
                )[:5]
                
                for disease, scores in sorted_diseases:
                    if scores['support'] > 0:
                        print(f"    {disease}:")
                        print(f"      Precision: {scores['precision']:.2f}")
                        print(f"      Recall: {scores['recall']:.2f}")
                        print(f"      F1-Score: {scores['f1']:.2f}")
        
        print("\n" + "="*60)
        print(f"Full report saved to: {output_file}")
        print("="*60 + "\n")


def main():
    """Main evaluation pipeline"""
    evaluator = ModelEvaluator()
    
    # Compare models
    results = evaluator.compare_models()
    
    # Generate report
    evaluator.generate_report(results)


if __name__ == "__main__":
    main()
