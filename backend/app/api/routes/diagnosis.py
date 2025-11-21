from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api import deps
from app.db.session import get_db
from app.models.user import User
from app.models.consultation import Consultation
from app.schemas.diagnosis import (
    DiagnosisRequest,
    DiagnosisResponse,
    ConsultationHistory,
    ConsultationDetail
)

router = APIRouter()

# Simple disease database for matching
DISEASE_DATABASE = {
    'Tension Headache': {
        'symptoms': ['persistent headache', 'pressure around head', 'muscle tension', 'fatigue'],
        'description': 'Most common type of headache caused by stress, poor posture, or muscle tension.',
        'recommendations': ['Stress management', 'Good posture', 'Regular breaks', 'NSAIDs', 'Adequate sleep'],
        'severity': 'mild',
        'speciality': 'Neurology'
    },
    'Migraine': {
        'symptoms': ['severe headache', 'nausea', 'light sensitivity', 'aura', 'throbbing pain'],
        'description': 'Intense throbbing headache often accompanied by nausea and sensitivity to light.',
        'recommendations': ['Dark quiet room', 'Migraine medication', 'Avoid triggers', 'Stay hydrated', 'Rest'],
        'severity': 'moderate',
        'speciality': 'Neurology'
    },
    'Type 2 Diabetes': {
        'symptoms': ['frequent urination', 'excessive thirst', 'fatigue', 'blurred vision', 'slow healing'],
        'description': 'Chronic condition affecting blood sugar regulation.',
        'recommendations': ['Diet modification', 'Regular exercise', 'Blood sugar monitoring', 'Medication', 'Weight management'],
        'severity': 'severe',
        'speciality': 'Endocrinology'
    },
    'Hypertension': {
        'symptoms': ['high blood pressure', 'headaches', 'shortness of breath', 'nosebleeds', 'dizziness'],
        'description': 'Persistently elevated blood pressure that can damage blood vessels.',
        'recommendations': ['Low sodium diet', 'Regular exercise', 'Stress reduction', 'Medication', 'Regular monitoring'],
        'severity': 'severe',
        'speciality': 'Cardiology'
    },
    'Asthma': {
        'symptoms': ['wheezing', 'shortness of breath', 'chest tightness', 'coughing', 'difficulty breathing'],
        'description': 'Chronic respiratory condition causing airway inflammation and narrowing.',
        'recommendations': ['Inhaler use', 'Avoid triggers', 'Action plan', 'Regular monitoring', 'Emergency plan'],
        'severity': 'moderate',
        'speciality': 'Pulmonology'
    },
    'Gastroenteritis': {
        'symptoms': ['nausea', 'vomiting', 'diarrhea', 'stomach cramps', 'fever'],
        'description': 'Inflammation of the digestive tract, usually caused by viral or bacterial infection.',
        'recommendations': ['Stay hydrated', 'Rest', 'Bland diet', 'Electrolyte replacement', 'Avoid dairy'],
        'severity': 'mild',
        'speciality': 'Gastroenterology'
    },
    'Allergic Rhinitis': {
        'symptoms': ['sneezing', 'runny nose', 'itchy eyes', 'congestion', 'post-nasal drip'],
        'description': 'Allergic reaction to airborne substances causing nasal inflammation.',
        'recommendations': ['Antihistamines', 'Avoid allergens', 'Nasal spray', 'Air purifier', 'Allergy testing'],
        'severity': 'mild',
        'speciality': 'Allergy & Immunology'
    },
    'Pneumonia': {
        'symptoms': ['cough', 'fever', 'chest pain', 'difficulty breathing', 'fatigue'],
        'description': 'Infection causing inflammation in the air sacs of the lungs.',
        'recommendations': ['Antibiotics', 'Rest', 'Fluids', 'Oxygen therapy', 'Hospital care if severe'],
        'severity': 'severe',
        'speciality': 'Pulmonology'
    },
    'Urinary Tract Infection': {
        'symptoms': ['burning urination', 'frequent urination', 'cloudy urine', 'pelvic pain', 'urgency'],
        'description': 'Bacterial infection affecting the urinary system.',
        'recommendations': ['Antibiotics', 'Drink plenty of water', 'Cranberry juice', 'Avoid irritants', 'Complete medication course'],
        'severity': 'moderate',
        'speciality': 'Urology'
    },
    'Eczema': {
        'symptoms': ['itchy skin', 'red patches', 'dry skin', 'rash', 'skin inflammation'],
        'description': 'Chronic skin condition causing inflammation and irritation.',
        'recommendations': ['Moisturize regularly', 'Avoid triggers', 'Topical steroids', 'Gentle cleansers', 'Cool compresses'],
        'severity': 'mild',
        'speciality': 'Dermatology'
    },
    'Osteoarthritis': {
        'symptoms': ['joint pain', 'stiffness', 'reduced mobility', 'swelling', 'grinding sensation'],
        'description': 'Degenerative joint disease causing cartilage breakdown.',
        'recommendations': ['Physical therapy', 'Weight management', 'Pain medication', 'Exercise', 'Joint protection'],
        'severity': 'moderate',
        'speciality': 'Orthopedics'
    },
    'Depression': {
        'symptoms': ['persistent sadness', 'loss of interest', 'fatigue', 'sleep changes', 'hopelessness'],
        'description': 'Mental health disorder affecting mood, thoughts, and daily functioning.',
        'recommendations': ['Therapy', 'Medication', 'Exercise', 'Social support', 'Healthy routine'],
        'severity': 'moderate',
        'speciality': 'Psychiatry'
    },
    'Anxiety Disorder': {
        'symptoms': ['excessive worry', 'restlessness', 'rapid heartbeat', 'sweating', 'panic attacks'],
        'description': 'Mental health condition characterized by persistent anxiety and fear.',
        'recommendations': ['Cognitive therapy', 'Relaxation techniques', 'Medication', 'Lifestyle changes', 'Stress management'],
        'severity': 'moderate',
        'speciality': 'Psychiatry'
    },
    'Hypothyroidism': {
        'symptoms': ['fatigue', 'weight gain', 'cold sensitivity', 'dry skin', 'hair loss'],
        'description': 'Underactive thyroid gland producing insufficient hormones.',
        'recommendations': ['Thyroid hormone replacement', 'Regular monitoring', 'Balanced diet', 'Exercise', 'Medication adherence'],
        'severity': 'moderate',
        'speciality': 'Endocrinology'
    },
    'Acid Reflux (GERD)': {
        'symptoms': ['heartburn', 'regurgitation', 'chest pain', 'difficulty swallowing', 'sour taste'],
        'description': 'Chronic digestive condition where stomach acid flows back into esophagus.',
        'recommendations': ['Avoid trigger foods', 'Eat smaller meals', 'Elevate head while sleeping', 'Antacids', 'Weight loss'],
        'severity': 'mild',
        'speciality': 'Gastroenterology'
    },
    'Anemia': {
        'symptoms': ['fatigue', 'weakness', 'pale skin', 'shortness of breath', 'dizziness'],
        'description': 'Condition where blood lacks adequate healthy red blood cells.',
        'recommendations': ['Iron supplements', 'Iron-rich diet', 'Vitamin B12', 'Treat underlying cause', 'Regular monitoring'],
        'severity': 'moderate',
        'speciality': 'Hematology'
    },
    'Sinusitis': {
        'symptoms': ['facial pain', 'nasal congestion', 'thick nasal discharge', 'headache', 'reduced smell'],
        'description': 'Inflammation of the sinuses causing congestion and pain.',
        'recommendations': ['Nasal irrigation', 'Decongestants', 'Steam inhalation', 'Antibiotics if bacterial', 'Pain relievers'],
        'severity': 'mild',
        'speciality': 'ENT'
    },
    'Bronchitis': {
        'symptoms': ['persistent cough', 'mucus production', 'chest discomfort', 'fatigue', 'mild fever'],
        'description': 'Inflammation of the bronchial tubes causing cough and mucus.',
        'recommendations': ['Rest', 'Fluids', 'Cough suppressants', 'Avoid irritants', 'Humidifier use'],
        'severity': 'mild',
        'speciality': 'Pulmonology'
    },
    'Conjunctivitis': {
        'symptoms': ['red eyes', 'itching', 'discharge', 'tearing', 'gritty feeling'],
        'description': 'Inflammation of the eye membrane causing redness and irritation.',
        'recommendations': ['Antibiotic drops', 'Avoid touching eyes', 'Clean discharge', 'Warm compress', 'Good hygiene'],
        'severity': 'mild',
        'speciality': 'Ophthalmology'
    },
    'Kidney Stones': {
        'symptoms': ['severe flank pain', 'blood in urine', 'nausea', 'frequent urination', 'painful urination'],
        'description': 'Hard deposits of minerals forming in the kidneys.',
        'recommendations': ['Drink plenty of water', 'Pain medication', 'Medical procedures if large', 'Dietary changes', 'Strain urine'],
        'severity': 'severe',
        'speciality': 'Nephrology'
    },
    'Irritable Bowel Syndrome': {
        'symptoms': ['abdominal pain', 'bloating', 'diarrhea', 'constipation', 'gas'],
        'description': 'Chronic disorder affecting the large intestine.',
        'recommendations': ['Dietary modifications', 'Stress management', 'Fiber supplements', 'Probiotics', 'Avoid triggers'],
        'severity': 'moderate',
        'speciality': 'Gastroenterology'
    },
    'Psoriasis': {
        'symptoms': ['red patches', 'silvery scales', 'dry cracked skin', 'itching', 'burning'],
        'description': 'Autoimmune condition causing rapid skin cell buildup.',
        'recommendations': ['Topical treatments', 'Moisturize', 'Avoid triggers', 'UV therapy', 'Systemic medications'],
        'severity': 'moderate',
        'speciality': 'Dermatology'
    },
    'Vertigo': {
        'symptoms': ['spinning sensation', 'dizziness', 'nausea', 'balance problems', 'vomiting'],
        'description': 'Sensation of spinning or loss of balance.',
        'recommendations': ['Vestibular therapy', 'Medication', 'Avoid sudden movements', 'Hydration', 'Treat underlying cause'],
        'severity': 'moderate',
        'speciality': 'Neurology'
    },
    'Gout': {
        'symptoms': ['severe joint pain', 'swelling', 'redness', 'warmth', 'limited mobility'],
        'description': 'Form of arthritis caused by uric acid crystal buildup in joints.',
        'recommendations': ['Anti-inflammatory drugs', 'Low-purine diet', 'Hydration', 'Avoid alcohol', 'Weight management'],
        'severity': 'moderate',
        'speciality': 'Rheumatology'
    },
    'Sleep Apnea': {
        'symptoms': ['loud snoring', 'breathing pauses', 'daytime fatigue', 'morning headache', 'irritability'],
        'description': 'Sleep disorder where breathing repeatedly stops and starts.',
        'recommendations': ['CPAP machine', 'Weight loss', 'Sleep position change', 'Avoid alcohol', 'Oral appliances'],
        'severity': 'moderate',
        'speciality': 'Sleep Medicine'
    },
    'Celiac Disease': {
        'symptoms': ['diarrhea', 'bloating', 'abdominal pain', 'fatigue', 'weight loss'],
        'description': 'Autoimmune disorder triggered by gluten consumption.',
        'recommendations': ['Strict gluten-free diet', 'Nutritional supplements', 'Regular monitoring', 'Dietitian consultation', 'Label reading'],
        'severity': 'moderate',
        'speciality': 'Gastroenterology'
    },
    'Shingles': {
        'symptoms': ['painful rash', 'blisters', 'burning sensation', 'itching', 'fever'],
        'description': 'Viral infection causing painful rash from reactivated chickenpox virus.',
        'recommendations': ['Antiviral medication', 'Pain management', 'Cool compresses', 'Calamine lotion', 'Rest'],
        'severity': 'moderate',
        'speciality': 'Dermatology'
    },
    'Chronic Fatigue Syndrome': {
        'symptoms': ['extreme fatigue', 'sleep problems', 'muscle pain', 'memory issues', 'headaches'],
        'description': 'Complex disorder characterized by extreme fatigue not improved by rest.',
        'recommendations': ['Paced activity', 'Sleep hygiene', 'Cognitive therapy', 'Symptom management', 'Gradual exercise'],
        'severity': 'moderate',
        'speciality': 'Internal Medicine'
    },
    'Influenza': {
        'symptoms': ['high fever', 'body aches', 'chills', 'cough', 'fatigue'],
        'description': 'Viral respiratory infection causing fever and body aches.',
        'recommendations': ['Rest', 'Fluids', 'Antiviral medication', 'Fever reducers', 'Isolation'],
        'severity': 'moderate',
        'speciality': 'Infectious Disease'
    },
    'COVID-19': {
        'symptoms': ['fever', 'cough', 'loss of taste', 'loss of smell', 'fatigue'],
        'description': 'Coronavirus infection affecting respiratory system.',
        'recommendations': ['Isolation', 'Rest', 'Fluids', 'Monitor oxygen', 'Medical care if severe'],
        'severity': 'moderate',
        'speciality': 'Infectious Disease'
    },
    'Strep Throat': {
        'symptoms': ['severe sore throat', 'painful swallowing', 'fever', 'swollen tonsils', 'white patches'],
        'description': 'Bacterial throat infection requiring antibiotic treatment.',
        'recommendations': ['Antibiotics', 'Rest', 'Warm liquids', 'Pain relievers', 'Throat lozenges'],
        'severity': 'moderate',
        'speciality': 'ENT'
    },
    'Mononucleosis': {
        'symptoms': ['extreme fatigue', 'sore throat', 'fever', 'swollen lymph nodes', 'enlarged spleen'],
        'description': 'Viral infection causing prolonged fatigue and sore throat.',
        'recommendations': ['Rest', 'Fluids', 'Avoid contact sports', 'Pain relievers', 'Gradual return to activity'],
        'severity': 'moderate',
        'speciality': 'Infectious Disease'
    },
    'Tuberculosis': {
        'symptoms': ['persistent cough', 'night sweats', 'weight loss', 'fever', 'blood in sputum'],
        'description': 'Bacterial lung infection requiring prolonged treatment.',
        'recommendations': ['Antibiotic therapy', 'Isolation', 'Nutritional support', 'Regular monitoring', 'Complete treatment course'],
        'severity': 'severe',
        'speciality': 'Pulmonology'
    },
    'Malaria': {
        'symptoms': ['high fever', 'chills', 'sweating', 'headache', 'nausea'],
        'description': 'Parasitic infection transmitted by mosquitoes.',
        'recommendations': ['Antimalarial medication', 'Hospitalization if severe', 'Fluids', 'Fever management', 'Prevention measures'],
        'severity': 'severe',
        'speciality': 'Infectious Disease'
    },
    'Dengue Fever': {
        'symptoms': ['high fever', 'severe headache', 'joint pain', 'rash', 'bleeding'],
        'description': 'Mosquito-borne viral infection causing severe flu-like symptoms.',
        'recommendations': ['Rest', 'Fluids', 'Pain relievers (avoid aspirin)', 'Monitor platelet count', 'Hospital care if severe'],
        'severity': 'severe',
        'speciality': 'Infectious Disease'
    },
    'Chickenpox': {
        'symptoms': ['itchy rash', 'blisters', 'fever', 'fatigue', 'loss of appetite'],
        'description': 'Highly contagious viral infection causing itchy rash.',
        'recommendations': ['Calamine lotion', 'Antihistamines', 'Rest', 'Avoid scratching', 'Isolation'],
        'severity': 'mild',
        'speciality': 'Infectious Disease'
    },
    'Measles': {
        'symptoms': ['high fever', 'cough', 'runny nose', 'red eyes', 'rash'],
        'description': 'Highly contagious viral infection preventable by vaccination.',
        'recommendations': ['Rest', 'Fluids', 'Fever reducers', 'Vitamin A', 'Isolation'],
        'severity': 'moderate',
        'speciality': 'Infectious Disease'
    },
    'Mumps': {
        'symptoms': ['swollen salivary glands', 'fever', 'headache', 'muscle aches', 'jaw pain'],
        'description': 'Viral infection causing swelling of salivary glands.',
        'recommendations': ['Rest', 'Fluids', 'Soft foods', 'Pain relievers', 'Warm/cold compresses'],
        'severity': 'mild',
        'speciality': 'Infectious Disease'
    },
    'Hepatitis A': {
        'symptoms': ['jaundice', 'fatigue', 'nausea', 'abdominal pain', 'dark urine'],
        'description': 'Viral liver infection spread through contaminated food/water.',
        'recommendations': ['Rest', 'Avoid alcohol', 'Nutritious diet', 'Hydration', 'Monitor liver function'],
        'severity': 'moderate',
        'speciality': 'Gastroenterology'
    },
    'Hepatitis B': {
        'symptoms': ['jaundice', 'fatigue', 'abdominal pain', 'joint pain', 'nausea'],
        'description': 'Viral liver infection that can become chronic.',
        'recommendations': ['Antiviral medication', 'Regular monitoring', 'Avoid alcohol', 'Vaccination for contacts', 'Liver function tests'],
        'severity': 'severe',
        'speciality': 'Gastroenterology'
    },
    'Hepatitis C': {
        'symptoms': ['fatigue', 'jaundice', 'abdominal pain', 'dark urine', 'joint pain'],
        'description': 'Chronic viral liver infection requiring treatment.',
        'recommendations': ['Antiviral therapy', 'Avoid alcohol', 'Regular monitoring', 'Liver function tests', 'Treatment adherence'],
        'severity': 'severe',
        'speciality': 'Gastroenterology'
    },
    'Coronary Artery Disease': {
        'symptoms': ['chest pain', 'shortness of breath', 'fatigue', 'heart palpitations', 'weakness'],
        'description': 'Narrowing of coronary arteries reducing blood flow to heart.',
        'recommendations': ['Medication', 'Lifestyle changes', 'Exercise', 'Diet modification', 'Stress management'],
        'severity': 'severe',
        'speciality': 'Cardiology'
    },
    'Heart Failure': {
        'symptoms': ['shortness of breath', 'fatigue', 'swollen legs', 'rapid heartbeat', 'reduced exercise tolerance'],
        'description': 'Condition where heart cannot pump blood effectively.',
        'recommendations': ['Medication', 'Fluid restriction', 'Low sodium diet', 'Regular monitoring', 'Exercise as tolerated'],
        'severity': 'severe',
        'speciality': 'Cardiology'
    },
    'Atrial Fibrillation': {
        'symptoms': ['irregular heartbeat', 'palpitations', 'fatigue', 'dizziness', 'shortness of breath'],
        'description': 'Irregular heart rhythm increasing stroke risk.',
        'recommendations': ['Medication', 'Blood thinners', 'Rate control', 'Cardioversion if needed', 'Regular monitoring'],
        'severity': 'severe',
        'speciality': 'Cardiology'
    },
    'Deep Vein Thrombosis': {
        'symptoms': ['leg swelling', 'leg pain', 'warmth', 'redness', 'tenderness'],
        'description': 'Blood clot in deep vein, usually in leg.',
        'recommendations': ['Blood thinners', 'Compression stockings', 'Elevation', 'Movement', 'Medical monitoring'],
        'severity': 'severe',
        'speciality': 'Vascular Surgery'
    },
    'Pulmonary Embolism': {
        'symptoms': ['sudden shortness of breath', 'chest pain', 'cough', 'rapid heartbeat', 'anxiety'],
        'description': 'Blood clot in lung arteries, life-threatening emergency.',
        'recommendations': ['Emergency care', 'Blood thinners', 'Oxygen therapy', 'Hospital admission', 'Clot removal if severe'],
        'severity': 'severe',
        'speciality': 'Pulmonology'
    },
    'COPD': {
        'symptoms': ['chronic cough', 'shortness of breath', 'wheezing', 'chest tightness', 'mucus production'],
        'description': 'Progressive lung disease limiting airflow.',
        'recommendations': ['Quit smoking', 'Inhalers', 'Pulmonary rehabilitation', 'Oxygen therapy', 'Vaccinations'],
        'severity': 'severe',
        'speciality': 'Pulmonology'
    },
    'Emphysema': {
        'symptoms': ['shortness of breath', 'chronic cough', 'wheezing', 'fatigue', 'weight loss'],
        'description': 'Lung condition causing air sac damage.',
        'recommendations': ['Quit smoking', 'Bronchodilators', 'Oxygen therapy', 'Pulmonary rehabilitation', 'Breathing exercises'],
        'severity': 'severe',
        'speciality': 'Pulmonology'
    },
    'Lung Cancer': {
        'symptoms': ['persistent cough', 'chest pain', 'weight loss', 'shortness of breath', 'coughing blood'],
        'description': 'Malignant tumor in lung tissue.',
        'recommendations': ['Oncology consultation', 'Surgery', 'Chemotherapy', 'Radiation', 'Supportive care'],
        'severity': 'severe',
        'speciality': 'Oncology'
    },
    'Breast Cancer': {
        'symptoms': ['breast lump', 'breast pain', 'nipple discharge', 'skin changes', 'swelling'],
        'description': 'Malignant tumor in breast tissue.',
        'recommendations': ['Oncology consultation', 'Surgery', 'Chemotherapy', 'Radiation', 'Hormone therapy'],
        'severity': 'severe',
        'speciality': 'Oncology'
    },
    'Colorectal Cancer': {
        'symptoms': ['rectal bleeding', 'abdominal pain', 'weight loss', 'bowel habit changes', 'fatigue'],
        'description': 'Malignant tumor in colon or rectum.',
        'recommendations': ['Oncology consultation', 'Surgery', 'Chemotherapy', 'Radiation', 'Regular screening'],
        'severity': 'severe',
        'speciality': 'Oncology'
    },
    'Prostate Cancer': {
        'symptoms': ['urinary problems', 'blood in urine', 'pelvic pain', 'erectile dysfunction', 'bone pain'],
        'description': 'Malignant tumor in prostate gland.',
        'recommendations': ['Oncology consultation', 'Active surveillance', 'Surgery', 'Radiation', 'Hormone therapy'],
        'severity': 'severe',
        'speciality': 'Oncology'
    },
    'Stroke': {
        'symptoms': ['facial drooping', 'arm weakness', 'speech difficulty', 'sudden headache', 'vision problems'],
        'description': 'Brain damage from interrupted blood supply.',
        'recommendations': ['Emergency care', 'Clot-busting drugs', 'Rehabilitation', 'Blood pressure control', 'Lifestyle changes'],
        'severity': 'severe',
        'speciality': 'Neurology'
    },
    'Epilepsy': {
        'symptoms': ['seizures', 'loss of consciousness', 'muscle spasms', 'confusion', 'staring spells'],
        'description': 'Neurological disorder causing recurrent seizures.',
        'recommendations': ['Anti-seizure medication', 'Avoid triggers', 'Regular sleep', 'Safety precautions', 'Medical monitoring'],
        'severity': 'severe',
        'speciality': 'Neurology'
    },
    'Multiple Sclerosis': {
        'symptoms': ['numbness', 'weakness', 'vision problems', 'fatigue', 'balance issues'],
        'description': 'Autoimmune disease affecting brain and spinal cord.',
        'recommendations': ['Disease-modifying therapy', 'Physical therapy', 'Symptom management', 'Regular monitoring', 'Lifestyle modifications'],
        'severity': 'severe',
        'speciality': 'Neurology'
    },
    'Parkinsons Disease': {
        'symptoms': ['tremor', 'slow movement', 'stiffness', 'balance problems', 'speech changes'],
        'description': 'Progressive neurological disorder affecting movement.',
        'recommendations': ['Medication', 'Physical therapy', 'Exercise', 'Speech therapy', 'Occupational therapy'],
        'severity': 'severe',
        'speciality': 'Neurology'
    },
    'Alzheimers Disease': {
        'symptoms': ['memory loss', 'confusion', 'personality changes', 'difficulty speaking', 'disorientation'],
        'description': 'Progressive brain disorder affecting memory and cognition.',
        'recommendations': ['Medication', 'Cognitive stimulation', 'Routine establishment', 'Safety measures', 'Caregiver support'],
        'severity': 'severe',
        'speciality': 'Neurology'
    },
    'Rheumatoid Arthritis': {
        'symptoms': ['joint pain', 'swelling', 'stiffness', 'fatigue', 'fever'],
        'description': 'Autoimmune disease causing joint inflammation.',
        'recommendations': ['Disease-modifying drugs', 'Anti-inflammatories', 'Physical therapy', 'Joint protection', 'Regular monitoring'],
        'severity': 'moderate',
        'speciality': 'Rheumatology'
    },
    'Lupus': {
        'symptoms': ['joint pain', 'rash', 'fatigue', 'fever', 'kidney problems'],
        'description': 'Autoimmune disease affecting multiple organs.',
        'recommendations': ['Immunosuppressants', 'Anti-inflammatories', 'Sun protection', 'Regular monitoring', 'Lifestyle modifications'],
        'severity': 'severe',
        'speciality': 'Rheumatology'
    },
    'Fibromyalgia': {
        'symptoms': ['widespread pain', 'fatigue', 'sleep problems', 'cognitive issues', 'headaches'],
        'description': 'Chronic condition causing widespread musculoskeletal pain.',
        'recommendations': ['Pain management', 'Exercise', 'Sleep hygiene', 'Stress reduction', 'Cognitive therapy'],
        'severity': 'moderate',
        'speciality': 'Rheumatology'
    },
    'Chronic Kidney Disease': {
        'symptoms': ['fatigue', 'swelling', 'urination changes', 'nausea', 'shortness of breath'],
        'description': 'Progressive loss of kidney function.',
        'recommendations': ['Blood pressure control', 'Diet modification', 'Medication', 'Regular monitoring', 'Dialysis if advanced'],
        'severity': 'severe',
        'speciality': 'Nephrology'
    },
    'Acute Kidney Injury': {
        'symptoms': ['decreased urination', 'swelling', 'fatigue', 'confusion', 'nausea'],
        'description': 'Sudden loss of kidney function.',
        'recommendations': ['Hospital care', 'Treat underlying cause', 'Fluid management', 'Dialysis if needed', 'Medication adjustment'],
        'severity': 'severe',
        'speciality': 'Nephrology'
    },
    'Polycystic Ovary Syndrome': {
        'symptoms': ['irregular periods', 'excess hair growth', 'acne', 'weight gain', 'infertility'],
        'description': 'Hormonal disorder affecting women of reproductive age.',
        'recommendations': ['Birth control pills', 'Metformin', 'Weight management', 'Exercise', 'Fertility treatment if needed'],
        'severity': 'moderate',
        'speciality': 'Gynecology'
    },
    'Endometriosis': {
        'symptoms': ['pelvic pain', 'painful periods', 'pain during intercourse', 'infertility', 'heavy bleeding'],
        'description': 'Tissue similar to uterine lining grows outside uterus.',
        'recommendations': ['Pain medication', 'Hormone therapy', 'Surgery', 'Fertility treatment', 'Lifestyle modifications'],
        'severity': 'moderate',
        'speciality': 'Gynecology'
    },
    'Benign Prostatic Hyperplasia': {
        'symptoms': ['frequent urination', 'weak stream', 'difficulty starting urination', 'incomplete emptying', 'nighttime urination'],
        'description': 'Non-cancerous enlargement of prostate gland.',
        'recommendations': ['Medication', 'Lifestyle changes', 'Bladder training', 'Surgery if severe', 'Regular monitoring'],
        'severity': 'moderate',
        'speciality': 'Urology'
    },
    'Erectile Dysfunction': {
        'symptoms': ['difficulty achieving erection', 'difficulty maintaining erection', 'reduced sexual desire'],
        'description': 'Inability to achieve or maintain erection.',
        'recommendations': ['Medication', 'Lifestyle changes', 'Counseling', 'Treat underlying conditions', 'Vacuum devices'],
        'severity': 'mild',
        'speciality': 'Urology'
    },
    'Bipolar Disorder': {
        'symptoms': ['mood swings', 'manic episodes', 'depressive episodes', 'energy changes', 'sleep changes'],
        'description': 'Mental disorder causing extreme mood swings.',
        'recommendations': ['Mood stabilizers', 'Therapy', 'Routine maintenance', 'Avoid triggers', 'Support groups'],
        'severity': 'severe',
        'speciality': 'Psychiatry'
    },
    'Schizophrenia': {
        'symptoms': ['hallucinations', 'delusions', 'disorganized thinking', 'social withdrawal', 'lack of motivation'],
        'description': 'Severe mental disorder affecting perception and behavior.',
        'recommendations': ['Antipsychotic medication', 'Therapy', 'Social support', 'Vocational training', 'Family education'],
        'severity': 'severe',
        'speciality': 'Psychiatry'
    },
    'PTSD': {
        'symptoms': ['flashbacks', 'nightmares', 'anxiety', 'avoidance', 'hypervigilance'],
        'description': 'Mental health condition triggered by traumatic event.',
        'recommendations': ['Trauma therapy', 'Medication', 'Support groups', 'Stress management', 'Gradual exposure'],
        'severity': 'moderate',
        'speciality': 'Psychiatry'
    },
    'OCD': {
        'symptoms': ['obsessive thoughts', 'compulsive behaviors', 'anxiety', 'repetitive actions', 'distress'],
        'description': 'Mental disorder with unwanted repetitive thoughts and behaviors.',
        'recommendations': ['Cognitive behavioral therapy', 'Medication', 'Exposure therapy', 'Stress management', 'Support groups'],
        'severity': 'moderate',
        'speciality': 'Psychiatry'
    },
    'ADHD': {
        'symptoms': ['inattention', 'hyperactivity', 'impulsivity', 'disorganization', 'difficulty focusing'],
        'description': 'Neurodevelopmental disorder affecting attention and behavior.',
        'recommendations': ['Medication', 'Behavioral therapy', 'Organizational skills', 'Exercise', 'Routine establishment'],
        'severity': 'moderate',
        'speciality': 'Psychiatry'
    },
    'Autism Spectrum Disorder': {
        'symptoms': ['social difficulties', 'communication challenges', 'repetitive behaviors', 'sensory sensitivities', 'restricted interests'],
        'description': 'Developmental disorder affecting communication and behavior.',
        'recommendations': ['Behavioral therapy', 'Speech therapy', 'Occupational therapy', 'Social skills training', 'Family support'],
        'severity': 'moderate',
        'speciality': 'Psychiatry'
    },
    'Acne': {
        'symptoms': ['pimples', 'blackheads', 'whiteheads', 'oily skin', 'scarring'],
        'description': 'Skin condition causing pimples and blemishes.',
        'recommendations': ['Topical treatments', 'Oral medication', 'Good hygiene', 'Avoid picking', 'Dermatologist consultation'],
        'severity': 'mild',
        'speciality': 'Dermatology'
    },
    'Rosacea': {
        'symptoms': ['facial redness', 'visible blood vessels', 'bumps', 'eye irritation', 'thickened skin'],
        'description': 'Chronic skin condition causing facial redness.',
        'recommendations': ['Topical treatments', 'Avoid triggers', 'Sun protection', 'Gentle skincare', 'Laser therapy'],
        'severity': 'mild',
        'speciality': 'Dermatology'
    },
    'Vitiligo': {
        'symptoms': ['white patches', 'loss of skin color', 'premature graying', 'color loss in mouth'],
        'description': 'Condition causing loss of skin pigmentation.',
        'recommendations': ['Topical corticosteroids', 'Light therapy', 'Skin grafting', 'Cosmetic camouflage', 'Sun protection'],
        'severity': 'mild',
        'speciality': 'Dermatology'
    },
    'Melanoma': {
        'symptoms': ['changing mole', 'irregular borders', 'multiple colors', 'large size', 'evolving appearance'],
        'description': 'Most serious type of skin cancer.',
        'recommendations': ['Surgical removal', 'Oncology consultation', 'Immunotherapy', 'Regular skin checks', 'Sun protection'],
        'severity': 'severe',
        'speciality': 'Dermatology'
    },
    'Cataracts': {
        'symptoms': ['cloudy vision', 'faded colors', 'glare sensitivity', 'poor night vision', 'double vision'],
        'description': 'Clouding of eye lens affecting vision.',
        'recommendations': ['Surgery', 'Stronger glasses', 'Better lighting', 'Anti-glare sunglasses', 'Regular eye exams'],
        'severity': 'moderate',
        'speciality': 'Ophthalmology'
    },
    'Glaucoma': {
        'symptoms': ['vision loss', 'eye pain', 'headache', 'halos around lights', 'nausea'],
        'description': 'Eye condition damaging optic nerve.',
        'recommendations': ['Eye drops', 'Laser treatment', 'Surgery', 'Regular monitoring', 'Medication adherence'],
        'severity': 'severe',
        'speciality': 'Ophthalmology'
    },
    'Macular Degeneration': {
        'symptoms': ['blurred vision', 'dark areas in vision', 'difficulty recognizing faces', 'straight lines appear wavy'],
        'description': 'Progressive eye disease affecting central vision.',
        'recommendations': ['Anti-VEGF injections', 'Vitamins', 'Lifestyle changes', 'Low vision aids', 'Regular monitoring'],
        'severity': 'severe',
        'speciality': 'Ophthalmology'
    },
    'Hearing Loss': {
        'symptoms': ['difficulty hearing', 'ringing in ears', 'asking for repetition', 'turning up volume', 'muffled sounds'],
        'description': 'Partial or total inability to hear.',
        'recommendations': ['Hearing aids', 'Cochlear implants', 'Avoid loud noises', 'Regular check-ups', 'Communication strategies'],
        'severity': 'moderate',
        'speciality': 'ENT'
    },
    'Tinnitus': {
        'symptoms': ['ringing in ears', 'buzzing', 'hissing', 'clicking', 'roaring sounds'],
        'description': 'Perception of noise or ringing in ears.',
        'recommendations': ['Sound therapy', 'Hearing aids', 'Stress management', 'Avoid loud noises', 'Cognitive therapy'],
        'severity': 'mild',
        'speciality': 'ENT'
    },
    'Meniere Disease': {
        'symptoms': ['vertigo', 'hearing loss', 'tinnitus', 'ear fullness', 'nausea'],
        'description': 'Inner ear disorder causing vertigo and hearing loss.',
        'recommendations': ['Low sodium diet', 'Diuretics', 'Vestibular therapy', 'Avoid triggers', 'Surgery if severe'],
        'severity': 'moderate',
        'speciality': 'ENT'
    },
    'Appendicitis': {
        'symptoms': ['abdominal pain', 'nausea', 'vomiting', 'fever', 'loss of appetite'],
        'description': 'Inflammation of appendix requiring emergency surgery.',
        'recommendations': ['Emergency surgery', 'Antibiotics', 'Pain management', 'Hospital care', 'Recovery monitoring'],
        'severity': 'severe',
        'speciality': 'General Surgery'
    },
    'Gallstones': {
        'symptoms': ['abdominal pain', 'nausea', 'vomiting', 'indigestion', 'jaundice'],
        'description': 'Hardened deposits in gallbladder.',
        'recommendations': ['Surgery', 'Pain management', 'Low-fat diet', 'Medication', 'Avoid trigger foods'],
        'severity': 'moderate',
        'speciality': 'General Surgery'
    },
    'Hernia': {
        'symptoms': ['bulge', 'pain', 'discomfort', 'weakness', 'pressure sensation'],
        'description': 'Organ or tissue protruding through weak muscle.',
        'recommendations': ['Surgery', 'Avoid heavy lifting', 'Weight management', 'Support garments', 'Monitor for complications'],
        'severity': 'moderate',
        'speciality': 'General Surgery'
    },
    'Diverticulitis': {
        'symptoms': ['abdominal pain', 'fever', 'nausea', 'constipation', 'diarrhea'],
        'description': 'Inflammation of pouches in colon wall.',
        'recommendations': ['Antibiotics', 'Liquid diet', 'Rest', 'High-fiber diet after recovery', 'Surgery if recurrent'],
        'severity': 'moderate',
        'speciality': 'Gastroenterology'
    },
    'Peptic Ulcer': {
        'symptoms': ['stomach pain', 'bloating', 'heartburn', 'nausea', 'dark stools'],
        'description': 'Sores in stomach or small intestine lining.',
        'recommendations': ['Antibiotics', 'Acid reducers', 'Avoid NSAIDs', 'Stress management', 'Dietary changes'],
        'severity': 'moderate',
        'speciality': 'Gastroenterology'
    },
    'Pancreatitis': {
        'symptoms': ['severe abdominal pain', 'nausea', 'vomiting', 'fever', 'rapid pulse'],
        'description': 'Inflammation of pancreas.',
        'recommendations': ['Hospital care', 'Pain management', 'Fasting', 'IV fluids', 'Treat underlying cause'],
        'severity': 'severe',
        'speciality': 'Gastroenterology'
    },
    'Cirrhosis': {
        'symptoms': ['fatigue', 'jaundice', 'abdominal swelling', 'confusion', 'easy bruising'],
        'description': 'Severe scarring of liver from chronic damage.',
        'recommendations': ['Avoid alcohol', 'Medication', 'Nutritional support', 'Monitor complications', 'Liver transplant if severe'],
        'severity': 'severe',
        'speciality': 'Gastroenterology'
    },
    'Varicose Veins': {
        'symptoms': ['twisted veins', 'leg pain', 'swelling', 'heaviness', 'skin changes'],
        'description': 'Enlarged, twisted veins usually in legs.',
        'recommendations': ['Compression stockings', 'Exercise', 'Leg elevation', 'Sclerotherapy', 'Surgery if severe'],
        'severity': 'mild',
        'speciality': 'Vascular Surgery'
    },
    'Carpal Tunnel Syndrome': {
        'symptoms': ['hand numbness', 'tingling', 'weakness', 'pain', 'difficulty gripping'],
        'description': 'Nerve compression in wrist causing hand symptoms.',
        'recommendations': ['Wrist splint', 'Rest', 'Anti-inflammatories', 'Ergonomic changes', 'Surgery if severe'],
        'severity': 'moderate',
        'speciality': 'Orthopedics'
    },
    'Plantar Fasciitis': {
        'symptoms': ['heel pain', 'foot pain', 'stiffness', 'pain after rest', 'difficulty walking'],
        'description': 'Inflammation of tissue on bottom of foot.',
        'recommendations': ['Stretching', 'Proper footwear', 'Ice', 'Rest', 'Physical therapy'],
        'severity': 'mild',
        'speciality': 'Orthopedics'
    },
    'Sciatica': {
        'symptoms': ['leg pain', 'numbness', 'tingling', 'weakness', 'lower back pain'],
        'description': 'Pain along sciatic nerve from lower back to leg.',
        'recommendations': ['Physical therapy', 'Pain medication', 'Exercise', 'Heat/ice', 'Surgery if severe'],
        'severity': 'moderate',
        'speciality': 'Orthopedics'
    },
    'Tendonitis': {
        'symptoms': ['pain', 'tenderness', 'swelling', 'stiffness', 'difficulty moving'],
        'description': 'Inflammation of tendon.',
        'recommendations': ['Rest', 'Ice', 'Anti-inflammatories', 'Physical therapy', 'Avoid aggravating activities'],
        'severity': 'mild',
        'speciality': 'Orthopedics'
    }
}

def generate_diagnosis(problem: str, symptoms: str) -> dict:
    """
    Generate diagnosis using Medical AI (BioBERT embeddings) with pattern matching fallback.
    
    This uses state-of-the-art medical language models pre-trained on:
    - PubMed medical literature
    - Clinical notes and medical records
    - Medical terminology databases
    """
    combined_text = f"{problem} {symptoms}".lower()
    
    # Try to use Medical AI first
    try:
        from app.ml.medical_ai import get_medical_ai
        medical_ai = get_medical_ai()
        
        if medical_ai.is_loaded:
            # Use BioBERT semantic matching
            disease_scores = medical_ai.rank_diseases(combined_text, DISEASE_DATABASE)
            
            if disease_scores and disease_scores[0][1] > 0.3:  # Minimum similarity threshold
                best_disease_name, similarity = disease_scores[0]
                disease_info = DISEASE_DATABASE[best_disease_name]
                
                # Get confidence from AI model
                confidence_category, confidence_percent = medical_ai.get_confidence_score(similarity)
                
                return {
                    'diagnosis': best_disease_name,
                    'confidence': f"{confidence_category} ({confidence_percent}%)",
                    'description': disease_info['description'],
                    'severity': disease_info['severity'],
                    'speciality': disease_info['speciality'],
                    'recommendations': disease_info['recommendations'],
                    'other_conditions': [d[0] for d in disease_scores[1:4] if d[1] > 0.25],
                    'when_to_seek_help': 'Seek immediate medical attention if symptoms worsen, severe pain, or difficulty breathing occurs.'
                }
    except Exception as e:
        # Fall back to pattern matching if AI fails
        import logging
        logging.warning(f"Medical AI unavailable, using pattern matching: {e}")
    
    # Pattern matching fallback (original algorithm)
    best_match = None
    highest_score = 0
    
    for disease_name, disease_info in DISEASE_DATABASE.items():
        score = 0
        for symptom in disease_info['symptoms']:
            if symptom.lower() in combined_text:
                score += 2
            # Partial matching
            words = symptom.split(' ')
            for word in words:
                if word.lower() in combined_text and len(word) > 3:
                    score += 0.5
        
        if score > highest_score:
            highest_score = score
            best_match = {'name': disease_name, 'info': disease_info}
    
    if best_match and highest_score > 1:
        confidence_percent = min(95, int(60 + (highest_score * 8)))
        confidence_category = 'High' if confidence_percent >= 80 else 'Medium' if confidence_percent >= 60 else 'Low'
        
        return {
            'diagnosis': best_match['name'],
            'confidence': f"{confidence_category} ({confidence_percent}%)",
            'description': best_match['info']['description'],
            'severity': best_match['info']['severity'],
            'speciality': best_match['info']['speciality'],
            'recommendations': best_match['info']['recommendations'],
            'other_conditions': [d for d in DISEASE_DATABASE.keys() if d != best_match['name']][:3],
            'when_to_seek_help': 'Seek immediate medical attention if symptoms worsen, severe pain, or difficulty breathing occurs.'
        }
    
    return {
        'diagnosis': 'General Health Concern',
        'confidence': 'Medium (70%)',
        'description': 'Based on symptoms provided, further medical evaluation is recommended.',
        'severity': 'mild',
        'speciality': 'General Medicine',
        'recommendations': ['Consult healthcare provider', 'Maintain healthy lifestyle', 'Monitor symptoms'],
        'other_conditions': ['Stress-related', 'Nutritional deficiency', 'Sleep disorder'],
        'when_to_seek_help': 'Seek immediate medical attention if symptoms worsen or new concerning symptoms develop.'
    }

@router.post("/predict", response_model=DiagnosisResponse)
def predict_diagnosis(
    request: DiagnosisRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Submit a diagnosis request and get AI-powered prediction
    """
    # Generate diagnosis
    diagnosis_result = generate_diagnosis(request.chief_problem, request.symptoms)
    
    # Store consultation in database
    consultation = Consultation(
        user_id=current_user.id,
        patient_name=request.name,
        patient_age=request.age,
        patient_gender=request.gender,
        chief_problem=request.chief_problem,
        symptoms=request.symptoms,
        diagnosis=diagnosis_result['diagnosis'],
        confidence=diagnosis_result['confidence'],
        severity=diagnosis_result['severity'],
        speciality=diagnosis_result['speciality'],
        recommendations=diagnosis_result['recommendations'],
        other_conditions=diagnosis_result['other_conditions']
    )
    
    db.add(consultation)
    db.commit()
    db.refresh(consultation)
    
    return DiagnosisResponse(**diagnosis_result)

@router.get("/history", response_model=List[ConsultationHistory])
def get_consultation_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(deps.get_current_user),
    skip: int = 0,
    limit: int = 100
):
    """
    Retrieve user's consultation history
    """
    consultations = db.query(Consultation).filter(
        Consultation.user_id == current_user.id
    ).order_by(Consultation.created_at.desc()).offset(skip).limit(limit).all()
    
    return [
        ConsultationHistory(
            id=c.id,
            date=c.created_at.strftime('%Y-%m-%d'),
            problem=c.chief_problem,
            diagnosis=c.diagnosis,
            confidence=c.confidence,
            severity=c.severity
        )
        for c in consultations
    ]

@router.get("/history/{consultation_id}", response_model=ConsultationDetail)
def get_consultation_detail(
    consultation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Get detailed information about a specific consultation
    """
    consultation = db.query(Consultation).filter(
        Consultation.id == consultation_id,
        Consultation.user_id == current_user.id
    ).first()
    
    if not consultation:
        raise HTTPException(status_code=404, detail="Consultation not found")
    
    return consultation
