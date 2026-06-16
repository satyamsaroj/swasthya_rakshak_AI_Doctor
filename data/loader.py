import pandas as pd
import os


def load_knowledge_base():
    """
    Load knowledge base with disease precautions.
    """
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Load disease details from raw_data CSVs
    disease_details = {}
    
    raw_dir = os.path.join(base_dir, "..", "raw_data")
    
    # Load description
    try:
        desc_df = pd.read_csv(os.path.join(raw_dir, "description.csv"))
        for _, row in desc_df.iterrows():
            disease = str(row["Disease"]).strip()
            disease_details[disease] = {"description": str(row["Description"]).strip()}
    except FileNotFoundError:
        print("description.csv not found")
    
    # Load diets (parse array string)
    try:
        diets_df = pd.read_csv(os.path.join(raw_dir, "diets.csv"))
        for _, row in diets_df.iterrows():
            disease = str(row["Disease"]).strip()
            diets_str = str(row["Diet"]).strip()
            # Parse ['item1', 'item2'] format
            diets_list = eval(diets_str) if diets_str.startswith('[') else [diets_str]
            if disease in disease_details:
                disease_details[disease]["diets"] = diets_list
            else:
                disease_details[disease] = {"diets": diets_list}
    except:
        print("diets.csv not found or parse error")
    
    # Load medications (parse array string)
    try:
        meds_df = pd.read_csv(os.path.join(raw_dir, "medications.csv"))
        for _, row in meds_df.iterrows():
            disease = str(row["Disease"]).strip()
            meds_str = str(row["Medication"]).strip()
            meds_list = eval(meds_str) if meds_str.startswith('[') else [meds_str]
            if disease in disease_details:
                disease_details[disease]["medications"] = meds_list
            else:
                disease_details[disease] = {"medications": meds_list}
    except:
        print("medications.csv not found or parse error")
    
    # Load general advices (multiple per disease)
    try:
        advice_df = pd.read_csv(os.path.join(raw_dir, "General_Advices.csv"))
        advice_dict = {}
        for _, row in advice_df.iterrows():
            disease = str(row["disease"]).strip()
            advice = str(row["workout"]).strip()
            if disease not in advice_dict:
                advice_dict[disease] = []
            advice_dict[disease].append(advice)
        for disease, advices in advice_dict.items():
            if disease in disease_details:
                disease_details[disease]["advice"] = advices
            else:
                disease_details[disease] = {"advice": advices}
    except:
        print("General_Advices.csv not found or parse error")
    
    # Load precautions (keep existing)
    try:
        precautions_df = pd.read_csv(os.path.join(base_dir, "disease_precautions.csv"))
        for _, row in precautions_df.iterrows():
            disease = str(row["Disease"]).strip()
            prec = []
            for col in ["Precaution_1", "Precaution_2", "Precaution_3", "Precaution_4"]:
                p = str(row[col]).strip()
                if p and p != 'nan':
                    prec.append(p)
            if disease in disease_details:
                disease_details[disease]["precautions"] = prec
            else:
                disease_details[disease] = {"precautions": prec}
    except FileNotFoundError:
        print("disease_precautions.csv not found, skipping precautions")
    
    # Load other data
    diseases_df = pd.read_csv(os.path.join(base_dir, "diseases.csv"))
    disease_symptoms_df = pd.read_csv(os.path.join(base_dir, "disease_symptoms.csv"))
    symptoms_df = pd.read_csv(os.path.join(base_dir, "symptoms.csv"))
    emergency_df = pd.read_csv(os.path.join(base_dir, "emergency_symptoms.csv"))

    diseases = []

    # Map symptom_id → normalized symptom name
    symptom_map = {
        row["symptom_id"]: str(row["name"]).strip().lower()
        for _, row in symptoms_df.iterrows()
    }

    # Group disease_symptoms by disease_id
    grouped = disease_symptoms_df.groupby("disease_id")

    for _, disease_row in diseases_df.iterrows():

        disease_id = disease_row["disease_id"]
        disease_name = str(disease_row["name"]).strip()

        symptoms_dict = {}

        if disease_id in grouped.groups:

            for _, row in grouped.get_group(disease_id).iterrows():

                symptom_id = row["symptom_id"]
                weight = row["weight"]

                if symptom_id in symptom_map:

                    symptom_name = symptom_map[symptom_id]
                    symptom_name = " ".join(symptom_name.split())

                    symptoms_dict[symptom_name] = weight

        diseases.append({
            "name": disease_name,
            "symptoms": symptoms_dict
        })

    # Emergency symptoms (safe load even if structure varies)
    emergency_symptoms = set()

    if "symptom_id" in emergency_df.columns:
        for _, row in emergency_df.iterrows():
            sid = row["symptom_id"]
            if sid in symptom_map:
                emergency_symptoms.add(symptom_map[sid])
    elif "name" in emergency_df.columns:
        for _, row in emergency_df.iterrows():
            emergency_symptoms.add(str(row["name"]).strip().lower())

    return diseases, emergency_symptoms, disease_details
