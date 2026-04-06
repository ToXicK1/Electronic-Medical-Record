import pandas as pd
import numpy as np
import pickle
import os

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

# Ensure the models directory exists
os.makedirs("models", exist_ok=True)

# Load dataset
# The dataset has columns: ,Disease,Symptom_1,Symptom_2,Symptom_3,Symptom_4...
df = pd.read_csv("models/datasets/symtoms_df.csv")

# Extract symptom columns (skip the first two columns: index and Disease)
symptom_columns = df.columns[2:]

# Collect all symptoms and clean them
symptoms_set = set()

for col in symptom_columns:
    # Dropna and then strip whitespace from each symptom
    col_symptoms = df[col].dropna().unique()
    for s in col_symptoms:
        if isinstance(s, str):
            symptoms_set.add(s.strip())

# Sort symptoms for consistent indexing
all_symptoms = sorted(list(symptoms_set))

# Create symptom index
symptom_index = {symptom: i for i, symptom in enumerate(all_symptoms)}

# Feature matrix creation
X = np.zeros((len(df), len(all_symptoms)))

for i, row in df.iterrows():
    for col in symptom_columns:
        symptom = row[col]
        if pd.notna(symptom) and isinstance(symptom, str):
            clean_symptom = symptom.strip()
            if clean_symptom in symptom_index:
                X[i][symptom_index[clean_symptom]] = 1

# Target
y = df["Disease"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Train Random Forest with more robust settings
model = RandomForestClassifier(
    n_estimators=200,
    max_depth=None,
    min_samples_split=2,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

# Evaluate
pred = model.predict(X_test)
accuracy = accuracy_score(y_test, pred)
print(f"Model Accuracy: {accuracy * 100:.2f}%")

# Save model and symptom index
pickle.dump(model, open("models/random_forest_model.pkl", "wb"))
pickle.dump(symptom_index, open("models/symptom_index.pkl", "wb"))

print("Random Forest model and symptom index saved successfully.")
