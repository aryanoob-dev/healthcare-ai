"""
Test dataset with ground truth for accuracy evaluation
"""

# Ground truth test cases: (problem, symptoms, expected_diagnosis)
TEST_DATASET = [
    # Neurological
    ("severe headache", "throbbing pain, nausea, light sensitivity, aura", "Migraine"),
    ("headache", "persistent headache, pressure around head, muscle tension", "Tension Headache"),
    ("memory problems", "memory loss, confusion, personality changes, difficulty speaking", "Alzheimers Disease"),
    ("tremor", "tremor, slow movement, stiffness, balance problems", "Parkinsons Disease"),
    ("seizures", "seizures, loss of consciousness, muscle spasms, confusion", "Epilepsy"),
    ("dizziness", "spinning sensation, loss of balance, nausea", "Vertigo"),
    ("facial drooping", "facial drooping, arm weakness, speech difficulty, sudden headache", "Stroke"),
    
    # Cardiovascular
    ("high blood pressure", "headaches, dizziness, chest pain, shortness of breath", "Hypertension"),
    ("chest pain", "chest pain, shortness of breath, fatigue, heart palpitations", "Coronary Artery Disease"),
    ("irregular heartbeat", "irregular heartbeat, palpitations, fatigue, dizziness", "Atrial Fibrillation"),
    ("leg swelling", "leg swelling, leg pain, warmth, redness", "Deep Vein Thrombosis"),
    
    # Respiratory
    ("breathing problems", "wheezing, shortness of breath, chest tightness, coughing", "Asthma"),
    ("lung infection", "cough, fever, chest pain, difficulty breathing", "Pneumonia"),
    ("chronic cough", "chronic cough, shortness of breath, wheezing, chest tightness", "COPD"),
    ("flu symptoms", "high fever, body aches, chills, cough, fatigue", "Influenza"),
    ("covid symptoms", "fever, cough, loss of taste, loss of smell, fatigue", "COVID-19"),
    
    # Gastrointestinal
    ("stomach problems", "nausea, vomiting, diarrhea, abdominal cramps", "Gastroenteritis"),
    ("acid reflux", "heartburn, chest pain, difficulty swallowing, regurgitation", "Acid Reflux/GERD"),
    ("stomach pain", "stomach pain, bloating, heartburn, nausea", "Peptic Ulcer"),
    ("bowel problems", "abdominal pain, bloating, diarrhea, constipation", "Irritable Bowel Syndrome"),
    ("jaundice", "jaundice, fatigue, abdominal pain, dark urine", "Hepatitis B"),
    
    # Endocrine
    ("diabetes symptoms", "increased thirst, frequent urination, fatigue, blurred vision", "Type 2 Diabetes"),
    ("thyroid problems", "fatigue, weight gain, cold sensitivity, dry skin", "Hypothyroidism"),
    
    # Psychiatric
    ("depression", "persistent sadness, loss of interest, fatigue, sleep problems", "Depression"),
    ("anxiety", "excessive worry, restlessness, rapid heartbeat, difficulty concentrating", "Anxiety Disorder"),
    ("mood swings", "mood swings, manic episodes, depressive episodes, energy changes", "Bipolar Disorder"),
    ("trauma symptoms", "flashbacks, nightmares, anxiety, avoidance", "PTSD"),
    ("obsessive thoughts", "obsessive thoughts, compulsive behaviors, anxiety, repetitive actions", "OCD"),
    
    # Dermatological
    ("skin rash", "itchy rash, dry skin, redness, inflammation", "Eczema"),
    ("skin patches", "red patches, silvery scales, itching, dry skin", "Psoriasis"),
    ("painful rash", "painful rash, blisters, burning sensation, tingling", "Shingles"),
    ("acne", "pimples, blackheads, whiteheads, oily skin", "Acne"),
    
    # Musculoskeletal
    ("joint pain", "joint pain, swelling, stiffness, reduced mobility", "Osteoarthritis"),
    ("joint inflammation", "joint pain, swelling, stiffness, fatigue", "Rheumatoid Arthritis"),
    ("heel pain", "heel pain, foot pain, stiffness, pain after rest", "Plantar Fasciitis"),
    ("back pain", "leg pain, numbness, tingling, weakness, lower back pain", "Sciatica"),
    ("hand numbness", "hand numbness, tingling, weakness, pain", "Carpal Tunnel Syndrome"),
    
    # Infectious Diseases
    ("sore throat", "severe sore throat, painful swallowing, fever, swollen tonsils", "Strep Throat"),
    ("chickenpox", "itchy rash, blisters, fever, fatigue", "Chickenpox"),
    ("measles", "high fever, cough, runny nose, red eyes, rash", "Measles"),
    ("malaria", "high fever, chills, sweating, headache, nausea", "Malaria"),
    
    # Urological
    ("urinary problems", "painful urination, frequent urination, urgency, cloudy urine", "Urinary Tract Infection"),
    ("kidney pain", "severe back pain, nausea, vomiting, blood in urine", "Kidney Stones"),
    
    # Ophthalmological
    ("eye problems", "cloudy vision, faded colors, glare sensitivity, poor night vision", "Cataracts"),
    ("vision loss", "vision loss, eye pain, headache, halos around lights", "Glaucoma"),
    
    # ENT
    ("sinus problems", "facial pain, nasal congestion, headache, thick nasal discharge", "Sinusitis"),
    ("ear problems", "vertigo, hearing loss, tinnitus, ear fullness", "Meniere Disease"),
    
    # Hematological
    ("fatigue and weakness", "fatigue, weakness, pale skin, shortness of breath", "Anemia"),
]


def get_test_dataset():
    """Return the test dataset"""
    return TEST_DATASET


def get_dataset_size():
    """Return the size of test dataset"""
    return len(TEST_DATASET)
