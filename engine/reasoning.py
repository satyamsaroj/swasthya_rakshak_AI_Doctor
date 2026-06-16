# New_Project/engine/reasoning.py

from data.loader import load_knowledge_base
import math

# Global data (loaded in app.py but needed for check_emergency)
# Note: globals moved to app.py, this file only check_emergency

def check_emergency(profile, results=None, emergency_symptoms=set()):

    # Symptom-based emergency check
    for s in profile["symptoms"]:
        if s["name"] in emergency_symptoms:
            return True

    # Disease-based emergency check
    if results:

        emergency_diseases = [
            "Heart attack",
            "Paralysis (brain hemorrhage)",
            "Hypertension"
        ]

        for disease, score in results:
            if disease in emergency_diseases and score >= 40:
                return True

    return False
