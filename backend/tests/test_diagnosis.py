"""
Tests for diagnosis functionality
"""
import pytest
from app.api.routes.diagnosis import generate_diagnosis, DISEASE_DATABASE


class TestDiagnosisAlgorithm:
    """Test the diagnosis generation algorithm"""
    
    def test_migraine_diagnosis(self):
        """Test diagnosis of migraine"""
        result = generate_diagnosis(
            "severe headache",
            "throbbing pain, nausea, light sensitivity, aura"
        )
        assert result['diagnosis'] == 'Migraine'
        assert 'High' in result['confidence'] or 'Very High' in result['confidence']
    
    def test_diabetes_diagnosis(self):
        """Test diagnosis of diabetes"""
        result = generate_diagnosis(
            "increased thirst and urination",
            "frequent urination, excessive thirst, fatigue, blurred vision"
        )
        assert result['diagnosis'] == 'Type 2 Diabetes'
    
    def test_asthma_diagnosis(self):
        """Test diagnosis of asthma"""
        result = generate_diagnosis(
            "breathing problems",
            "wheezing, shortness of breath, chest tightness, coughing"
        )
        assert result['diagnosis'] == 'Asthma'
    
    def test_hypertension_diagnosis(self):
        """Test diagnosis of hypertension"""
        result = generate_diagnosis(
            "high blood pressure symptoms",
            "headaches, dizziness, chest pain, shortness of breath"
        )
        assert result['diagnosis'] == 'Hypertension'
    
    def test_influenza_diagnosis(self):
        """Test diagnosis of influenza"""
        result = generate_diagnosis(
            "flu symptoms",
            "high fever, body aches, chills, cough, fatigue"
        )
        assert result['diagnosis'] == 'Influenza'
    
    def test_covid_diagnosis(self):
        """Test diagnosis of COVID-19"""
        result = generate_diagnosis(
            "coronavirus symptoms",
            "fever, cough, loss of taste, loss of smell, fatigue"
        )
        assert result['diagnosis'] == 'COVID-19'
    
    def test_depression_diagnosis(self):
        """Test diagnosis of depression"""
        result = generate_diagnosis(
            "mental health issues",
            "persistent sadness, loss of interest, fatigue, sleep problems"
        )
        assert result['diagnosis'] == 'Depression'
    
    def test_anxiety_diagnosis(self):
        """Test diagnosis of anxiety"""
        result = generate_diagnosis(
            "anxiety symptoms",
            "excessive worry, restlessness, rapid heartbeat, difficulty concentrating"
        )
        assert result['diagnosis'] == 'Anxiety Disorder'
    
    def test_unknown_symptoms(self):
        """Test handling of unknown symptoms"""
        result = generate_diagnosis(
            "random symptoms",
            "xyz abc def"
        )
        assert result['diagnosis'] == 'General Health Concern'
    
    def test_confidence_score_format(self):
        """Test confidence score format"""
        result = generate_diagnosis(
            "headache",
            "persistent headache, pressure around head"
        )
        assert 'confidence' in result
        assert '(' in result['confidence'] and ')' in result['confidence']
        assert '%' in result['confidence']
    
    def test_recommendations_present(self):
        """Test that recommendations are provided"""
        result = generate_diagnosis(
            "headache",
            "persistent headache"
        )
        assert 'recommendations' in result
        assert len(result['recommendations']) > 0
    
    def test_severity_classification(self):
        """Test severity is properly classified"""
        result = generate_diagnosis(
            "headache",
            "persistent headache"
        )
        assert result['severity'] in ['mild', 'moderate', 'severe']
    
    def test_speciality_assigned(self):
        """Test that a medical specialty is assigned"""
        result = generate_diagnosis(
            "headache",
            "persistent headache"
        )
        assert 'speciality' in result
        assert len(result['speciality']) > 0
    
    def test_other_conditions_provided(self):
        """Test that other possible conditions are suggested"""
        result = generate_diagnosis(
            "headache",
            "persistent headache"
        )
        assert 'other_conditions' in result
        assert isinstance(result['other_conditions'], list)


class TestDiseaseDatabase:
    """Test the disease database structure"""
    
    def test_database_not_empty(self):
        """Test that database has diseases"""
        assert len(DISEASE_DATABASE) > 0
    
    def test_database_has_100_diseases(self):
        """Test that database has exactly 100 diseases"""
        assert len(DISEASE_DATABASE) == 100
    
    def test_all_diseases_have_symptoms(self):
        """Test that all diseases have symptoms defined"""
        for disease, info in DISEASE_DATABASE.items():
            assert 'symptoms' in info
            assert len(info['symptoms']) > 0
    
    def test_all_diseases_have_description(self):
        """Test that all diseases have descriptions"""
        for disease, info in DISEASE_DATABASE.items():
            assert 'description' in info
            assert len(info['description']) > 0
    
    def test_all_diseases_have_recommendations(self):
        """Test that all diseases have recommendations"""
        for disease, info in DISEASE_DATABASE.items():
            assert 'recommendations' in info
            assert len(info['recommendations']) > 0
    
    def test_all_diseases_have_severity(self):
        """Test that all diseases have severity classification"""
        for disease, info in DISEASE_DATABASE.items():
            assert 'severity' in info
            assert info['severity'] in ['mild', 'moderate', 'severe']
    
    def test_all_diseases_have_speciality(self):
        """Test that all diseases have medical specialty"""
        for disease, info in DISEASE_DATABASE.items():
            assert 'speciality' in info
            assert len(info['speciality']) > 0
