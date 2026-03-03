import joblib
import numpy as np

# Load trained model
model = joblib.load("models/diabetes_model.pkl")

# Example patient values
# Order must match training dataset:
# Pregnancies, Glucose, BloodPressure, SkinThickness,
# Insulin, BMI, DiabetesPedigreeFunction, Age

sample_input = np.array([[2, 150, 80, 20, 85, 32.5, 0.5, 45]])

prediction = model.predict(sample_input)
probability = model.predict_proba(sample_input)

if prediction[0] == 1:
    print("High Risk of Diabetes")
else:
    print("Low Risk of Diabetes")

print("Probability:", probability)
