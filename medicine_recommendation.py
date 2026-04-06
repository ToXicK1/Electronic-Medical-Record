import pickle
import numpy as np
import pandas as pd


# -----------------------------
# Load Model Files
# -----------------------------

model = pickle.load(open("models/svc.pkl", "rb"))
symptom_index = pickle.load(open("models/symptom_index.pkl", "rb"))



# -----------------------------
# Load Recommendation Datasets
# -----------------------------

description_df = pd.read_csv("models/datasets/description.csv")
precautions_df = pd.read_csv("models/datasets/precautions_df.csv")
medications_df = pd.read_csv("models/datasets/medications.csv")
diets_df = pd.read_csv("models/datasets/diets.csv")


# -----------------------------
# Symptom Vector Generator
# -----------------------------

def symptoms_to_vector(symptoms):

    vector = np.zeros(len(symptom_index))

    for symptom in symptoms:

        symptom = symptom.strip().lower()

        if symptom in symptom_index:
            vector[symptom_index[symptom]] = 1

    return vector.reshape(1, -1)


# -----------------------------
# Disease Prediction
# -----------------------------

def predict_disease(symptoms):

    input_vector = symptoms_to_vector(symptoms)

    prediction = model.predict(input_vector)[0]

    return prediction


# -----------------------------
# Get Disease Description
# -----------------------------

def get_description(disease):

    desc = description_df[description_df["Disease"] == disease]["Description"]

    if not desc.empty:
        return desc.values[0]

    return "No description available."


# -----------------------------
# Get Precautions
# -----------------------------

def get_precautions(disease):

    row = precautions_df[precautions_df["Disease"] == disease]

    if row.empty:
        return []

    precautions = row.iloc[0, 1:].dropna().values.tolist()

    return precautions


# -----------------------------
# Get Medicines
# -----------------------------

def get_medications(disease):

    meds = medications_df[medications_df["Disease"] == disease]["Medication"]

    return meds.values.tolist()


# -----------------------------
# Get Diet Recommendations
# -----------------------------

def get_diets(disease):

    diets = diets_df[diets_df["Disease"] == disease]["Diet"]

    return diets.values.tolist()


# -----------------------------
# Main Recommendation Function
# -----------------------------

def recommend(symptoms):

    disease = predict_disease(symptoms)

    result = {

        "predicted_disease": disease,

        "description": get_description(disease),

        "precautions": get_precautions(disease),

        "medications": get_medications(disease),

        "diet": get_diets(disease)

    }

    return result


# -----------------------------
# Example Test
# -----------------------------

if __name__ == "__main__":

    test_symptoms = [
        "itching",
        "skin_rash",
        "nodal_skin_eruptions"
    ]

    recommendation = recommend(test_symptoms)

    print("\nPrediction Result:\n")

    print("Disease:", recommendation["predicted_disease"])

    print("\nDescription:")
    print(recommendation["description"])

    print("\nPrecautions:")
    print(recommendation["precautions"])

    print("\nMedicines:")
    print(recommendation["medications"])

    print("\nDiet:")
    print(recommendation["diet"])