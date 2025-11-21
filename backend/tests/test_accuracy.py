"""
Accuracy evaluation tests
"""
import pytest
from app.api.routes.diagnosis import generate_diagnosis
from tests.test_dataset import get_test_dataset, get_dataset_size


class TestAccuracyMetrics:
    """Test accuracy of diagnosis system"""
    
    def test_overall_accuracy(self):
        """Test overall accuracy on test dataset"""
        dataset = get_test_dataset()
        correct = 0
        total = len(dataset)
        
        for problem, symptoms, expected in dataset:
            result = generate_diagnosis(problem, symptoms)
            if result['diagnosis'] == expected:
                correct += 1
        
        accuracy = (correct / total) * 100
        print(f"\n=== Accuracy Metrics ===")
        print(f"Total test cases: {total}")
        print(f"Correct predictions: {correct}")
        print(f"Accuracy: {accuracy:.2f}%")
        
        # Assert minimum acceptable accuracy
        assert accuracy >= 70, f"Accuracy {accuracy:.2f}% is below threshold of 70%"
    
    def test_high_confidence_accuracy(self):
        """Test accuracy of high confidence predictions"""
        dataset = get_test_dataset()
        high_conf_correct = 0
        high_conf_total = 0
        
        for problem, symptoms, expected in dataset:
            result = generate_diagnosis(problem, symptoms)
            if 'High' in result['confidence'] or 'Very High' in result['confidence']:
                high_conf_total += 1
                if result['diagnosis'] == expected:
                    high_conf_correct += 1
        
        if high_conf_total > 0:
            accuracy = (high_conf_correct / high_conf_total) * 100
            print(f"\n=== High Confidence Accuracy ===")
            print(f"High confidence cases: {high_conf_total}")
            print(f"Correct: {high_conf_correct}")
            print(f"Accuracy: {accuracy:.2f}%")
            
            # High confidence predictions should be more accurate
            assert accuracy >= 80, f"High confidence accuracy {accuracy:.2f}% is below threshold"
    
    def test_category_accuracy(self):
        """Test accuracy by medical category"""
        from collections import defaultdict
        
        dataset = get_test_dataset()
        category_stats = defaultdict(lambda: {'correct': 0, 'total': 0})
        
        # Map diseases to categories
        categories = {
            'Neurological': ['Migraine', 'Tension Headache', 'Alzheimers Disease', 'Parkinsons Disease', 
                           'Epilepsy', 'Vertigo', 'Stroke', 'Multiple Sclerosis'],
            'Cardiovascular': ['Hypertension', 'Coronary Artery Disease', 'Atrial Fibrillation', 
                             'Deep Vein Thrombosis', 'Heart Failure'],
            'Respiratory': ['Asthma', 'Pneumonia', 'COPD', 'Influenza', 'COVID-19', 'Bronchitis'],
            'Gastrointestinal': ['Gastroenteritis', 'Acid Reflux/GERD', 'Peptic Ulcer', 
                               'Irritable Bowel Syndrome', 'Hepatitis B', 'Hepatitis C'],
            'Endocrine': ['Type 2 Diabetes', 'Hypothyroidism'],
            'Psychiatric': ['Depression', 'Anxiety Disorder', 'Bipolar Disorder', 'PTSD', 'OCD'],
            'Dermatological': ['Eczema', 'Psoriasis', 'Shingles', 'Acne'],
            'Musculoskeletal': ['Osteoarthritis', 'Rheumatoid Arthritis', 'Plantar Fasciitis', 
                              'Sciatica', 'Carpal Tunnel Syndrome'],
        }
        
        # Find category for each disease
        disease_to_category = {}
        for category, diseases in categories.items():
            for disease in diseases:
                disease_to_category[disease] = category
        
        # Calculate accuracy per category
        for problem, symptoms, expected in dataset:
            result = generate_diagnosis(problem, symptoms)
            category = disease_to_category.get(expected, 'Other')
            category_stats[category]['total'] += 1
            if result['diagnosis'] == expected:
                category_stats[category]['correct'] += 1
        
        print(f"\n=== Category-wise Accuracy ===")
        for category, stats in sorted(category_stats.items()):
            if stats['total'] > 0:
                accuracy = (stats['correct'] / stats['total']) * 100
                print(f"{category}: {accuracy:.2f}% ({stats['correct']}/{stats['total']})")
    
    def test_precision_recall(self):
        """Calculate precision and recall for common diseases"""
        dataset = get_test_dataset()
        
        # Track predictions
        predictions = defaultdict(lambda: {'tp': 0, 'fp': 0, 'fn': 0})
        
        for problem, symptoms, expected in dataset:
            result = generate_diagnosis(problem, symptoms)
            predicted = result['diagnosis']
            
            if predicted == expected:
                predictions[expected]['tp'] += 1
            else:
                predictions[predicted]['fp'] += 1
                predictions[expected]['fn'] += 1
        
        print(f"\n=== Precision & Recall (Top Diseases) ===")
        
        # Calculate metrics for diseases with enough samples
        for disease, counts in sorted(predictions.items()):
            tp = counts['tp']
            fp = counts['fp']
            fn = counts['fn']
            
            if tp + fp > 0:
                precision = tp / (tp + fp)
            else:
                precision = 0
            
            if tp + fn > 0:
                recall = tp / (tp + fn)
            else:
                recall = 0
            
            if precision + recall > 0:
                f1 = 2 * (precision * recall) / (precision + recall)
            else:
                f1 = 0
            
            if tp > 0:  # Only show diseases with at least one correct prediction
                print(f"{disease}:")
                print(f"  Precision: {precision:.2f}")
                print(f"  Recall: {recall:.2f}")
                print(f"  F1-Score: {f1:.2f}")
