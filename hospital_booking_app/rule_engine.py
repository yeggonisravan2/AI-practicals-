"""
Rule-Based Triage Engine for Hospital Appointment Booking
Maps patient problem description, symptoms, and demographics to medical departments.
"""

import re
from typing import Dict, List, Tuple, Any


# Knowledge Base: Rules mapping departments to symptom keywords, phrases, and criteria
DEPARTMENT_RULES: Dict[str, Dict[str, Any]] = {
    "Cardiology": {
        "title": "Cardiology (Heart & Circulation)",
        "keywords": [
            "chest pain", "heart", "palpitation", "palpitations", "shortness of breath",
            "breathlessness", "angina", "high blood pressure", "hypertension", "bp high",
            "irregular heartbeat", "cardiac", "chest tightness", "chest pressure",
            "racing pulse", "fast heart rate", "heart flutter", "cholesterol"
        ],
        "weight": 2.0,
        "description": "Specializes in heart disorders, chest pain, and blood pressure conditions."
    },
    "Dermatology": {
        "title": "Dermatology (Skin, Hair & Nails)",
        "keywords": [
            "skin", "rash", "itching", "itchy", "eczema", "acne", "pimple", "pimples",
            "psoriasis", "hair fall", "hair loss", "dermatitis", "mole", "allergy on skin",
            "blister", "skin peeling", "hives", "urticaria", "fungal infection", "dandruff",
            "ringworm", "dry skin", "pigmentation"
        ],
        "weight": 1.5,
        "description": "Specializes in skin conditions, rashes, allergies, and hair/nail disorders."
    },
    "Neurology": {
        "title": "Neurology (Brain & Nervous System)",
        "keywords": [
            "headache", "migraine", "severe headache", "dizziness", "vertigo", "seizure",
            "fits", "epilepsy", "numbness", "tingling", "tremor", "tremors", "shaking hands",
            "memory loss", "confusion", "paralysis", "nerve pain", "neuropathy",
            "fainting", "blackout", "loss of balance"
        ],
        "weight": 1.8,
        "description": "Specializes in nervous system disorders, migraines, seizures, and nerve conditions."
    },
    "Orthopedics": {
        "title": "Orthopedics (Bones & Joints)",
        "keywords": [
            "bone", "joint", "joint pain", "knee pain", "back pain", "backache",
            "spine", "fracture", "broken bone", "arthritis", "shoulder pain",
            "neck pain", "sprain", "swollen ankle", "ligament", "sciatica", "hip pain",
            "tendon", "posture pain", "walking difficulty"
        ],
        "weight": 1.5,
        "description": "Specializes in musculoskeletal conditions, fractures, joints, and spine health."
    },
    "Pediatrics": {
        "title": "Pediatrics (Child Healthcare)",
        "keywords": [
            "child", "baby", "infant", "toddler", "newborn", "kid", "vaccination",
            "immunization", "growth check", "pediatric", "child fever", "bedwetting"
        ],
        "weight": 2.0,
        "age_threshold": 14,  # Patients under this age are prioritized to Pediatrics
        "description": "Specializes in infant, child, and adolescent health, growth, and pediatric illnesses."
    },
    "ENT": {
        "title": "ENT (Ear, Nose & Throat)",
        "keywords": [
            "ear", "earache", "ear pain", "hearing loss", "tinnitus", "ringing ear",
            "nose", "nasal", "sinus", "sinusitis", "blocked nose", "runny nose",
            "throat", "sore throat", "tonsil", "tonsillitis", "difficulty swallowing",
            "voice loss", "hoarse voice", "sneezing", "snoring"
        ],
        "weight": 1.5,
        "description": "Specializes in ear, nose, throat, sinus, and hearing conditions."
    },
    "Gastroenterology": {
        "title": "Gastroenterology (Digestive System)",
        "keywords": [
            "stomach", "stomach pain", "abdominal pain", "acid reflux", "heartburn",
            "acidity", "ulcer", "indigestion", "diarrhea", "loose motion", "constipation",
            "vomiting", "nausea", "gas", "bloating", "liver", "jaundice", "loss of appetite",
            "blood in stool", "gastric", "cramps in stomach"
        ],
        "weight": 1.6,
        "description": "Specializes in digestive system disorders, stomach issues, and liver health."
    },
    "Ophthalmology": {
        "title": "Ophthalmology (Eye Care)",
        "keywords": [
            "eye", "eyes", "vision", "blurred vision", "blurriness", "cataract",
            "eye pain", "red eye", "watery eyes", "dry eyes", "stye", "glaucoma",
            "double vision", "spectacles", "eye strain", "irritation in eye"
        ],
        "weight": 1.8,
        "description": "Specializes in eye diseases, vision correction, and eye surgery."
    },
    "Pulmonology": {
        "title": "Pulmonology (Lungs & Respiratory)",
        "keywords": [
            "lungs", "cough", "chronic cough", "dry cough", "phlegm", "asthma",
            "wheezing", "bronchitis", "pneumonia", "difficulty breathing",
            "smoker cough", "chest congestion"
        ],
        "weight": 1.7,
        "description": "Specializes in lungs, respiratory system, asthma, and chronic cough."
    },
    "General Medicine": {
        "title": "General Medicine (Primary Care)",
        "keywords": [
            "fever", "mild fever", "high temperature", "flu", "cold", "viral fever",
            "weakness", "fatigue", "body ache", "malaise", "general checkup",
            "routine checkup", "health checkup", "unwell", "shivering", "chills"
        ],
        "weight": 1.0,
        "description": "Primary healthcare, general illness, fevers, and routine examinations."
    }
}


def clean_text(text: str) -> str:
    """Normalize input text by lowering case and stripping punctuation."""
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    return ' '.join(text.split())


def triage_patient(problem_description: str,
                   patient_age: int = None,
                   selected_symptoms: List[str] = None) -> Dict[str, Any]:
    """
    Rule-Based Triage Engine:
    Evaluates patient's problem description, selected symptoms, and age
    to determine the most appropriate medical department.
    """
    if selected_symptoms is None:
        selected_symptoms = []

    combined_text = f"{problem_description or ''} {' '.join(selected_symptoms)}"
    cleaned_input = clean_text(combined_text)

    # 1. Rule Evaluation: Compute weighted score for each department
    department_scores: Dict[str, Dict[str, Any]] = {}

    for dept, rules in DEPARTMENT_RULES.items():
        matched = []
        score = 0.0

        for kw in rules["keywords"]:
            kw_clean = clean_text(kw)
            pattern = r'\b' + re.escape(kw_clean) + r'\b'
            matches = re.findall(pattern, cleaned_input)
            if matches:
                matched.append(kw)
                phrase_bonus = 1.0 + (0.5 * kw.count(' '))
                score += len(matches) * rules["weight"] * phrase_bonus

        department_scores[dept] = {
            "score": score,
            "matched_keywords": matched,
            "title": rules["title"]
        }

    # 2. Rule: Age-based pediatric triage
    is_pediatric_age = patient_age is not None and 0 <= patient_age < 14
    if is_pediatric_age:
        peds_score = department_scores["Pediatrics"]["score"]
        # Boost pediatrics score significantly for young children
        department_scores["Pediatrics"]["score"] = peds_score + 10.0
        department_scores["Pediatrics"]["matched_keywords"].append(f"Patient age {patient_age} (< 14)")

    # 3. Sort departments by score descending
    sorted_depts = sorted(
        department_scores.items(),
        key=lambda item: item[1]["score"],
        reverse=True
    )

    top_dept, top_data = sorted_depts[0]
    top_score = top_data["score"]
    matched_kws = top_data["matched_keywords"]

    # 4. Rule: Decision Thresholds & Explanation Generation
    if top_score >= 3.0:
        confidence = "High"
        assigned_dept = top_dept
        explanation = (
            f"Strong Rule Match: Detected symptoms ({', '.join(matched_kws)}) map directly to "
            f"{top_data['title']}."
        )
    elif top_score > 0.0:
        confidence = "Medium"
        assigned_dept = top_dept
        explanation = (
            f"Rule Match: Symptoms ({', '.join(matched_kws)}) indicate specialty care under "
            f"{top_data['title']}."
        )
    else:
        confidence = "General"
        assigned_dept = "General Medicine"
        explanation = (
            "Default Triage Rule: No specific organ-system keywords identified. "
            "Patient routed to General Medicine for comprehensive primary evaluation."
        )
        matched_kws = ["General Assessment"]

    alternatives = [
        {"department": d, "score": round(data["score"], 2)}
        for d, data in sorted_depts[1:3]
        if data["score"] > 0
    ]

    return {
        "department": assigned_dept,
        "department_title": DEPARTMENT_RULES[assigned_dept]["title"],
        "confidence": confidence,
        "score": round(top_score, 2),
        "matched_keywords": matched_kws,
        "explanation": explanation,
        "alternatives": alternatives
    }
