🧪 AI-Powered Medical Report Analyzer

An intelligent AI-based system that analyzes blood test reports using OCR + Machine Learning, predicts possible diseases, highlights abnormal parameters, and recommends appropriate medical specialists.

🚀 Overview

This project transforms static medical reports into an interactive health analysis system.

The application allows users to:

📷 Upload blood test report images

🔍 Automatically extract medical parameters using OCR

📊 Detect abnormal values

🤖 Predict possible diseases using ML

👩‍⚕️ Get specialist recommendations

Built using Python, Streamlit, Machine Learning, and OCR technologies.

✨ Key Features
1️⃣ OCR-Based Report Extraction

Extracts values from uploaded blood report images

Handles variations like:

Platelet / Platelets Count

CD4 / CD4 Count

Numbers with commas (e.g., 230,000)

2️⃣ Automated Abnormality Detection

Compares extracted values against medical reference ranges and marks them as:

🔴 High

🔵 Low

🟢 Normal

3️⃣ Multi-Disease Prediction

Machine learning model predicts:

Healthy

HIV

Dengue

Hepatitis

Anemia

Based on:

Hemoglobin

WBC

Platelet

Bilirubin

CD4

Viral markers (HIV, HBsAg, HCV)

4️⃣ Explainable AI Guidance

Provides human-readable explanations for predicted conditions.

5️⃣ Specialist Recommendation System

Suggests appropriate doctors based on predicted disease:

Infectious Disease Specialist

Hematologist

Hepatologist

General Physician

🧠 Novelty of the Project

Flexible OCR-based medical parameter detection

Integrated abnormality highlighting + ML prediction

Explainable health guidance

Specialist recommendation module

End-to-end workflow in a single Streamlit interface

🛠 Tech Stack

Python

Streamlit

Scikit-learn

Pandas

Joblib

Pytesseract (OCR)

Regex-based pattern matching

📂 Project Structure
AI_Medical_Report_Analyzer/
│
├── app.py
├── blood_disease_model.pkl
├── label_encoder.pkl
├── synthetic_blood_dataset.csv
├── requirements.txt
└── README.md
⚙️ Installation
1️⃣ Clone Repository
git clone https://github.com/your-username/AI_Medical_Report_Analyzer.git
cd AI_Medical_Report_Analyzer
2️⃣ Install Dependencies
pip install -r requirements.txt
3️⃣ Install Tesseract OCR

Download from:
https://github.com/tesseract-ocr/tesseract

After installation, set the path in app.py:

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
▶️ Run the Application
streamlit run app.py
📊 How It Works

User uploads blood report image

OCR extracts medical values

System checks for abnormal ranges

ML model predicts disease

App displays:

Prediction result

Health explanation

Recommended specialist

🔮 Future Improvements

PDF report support

Real-time hospital/doctor API integration

Deployment on cloud (Streamlit Cloud / AWS)

Deep learning-based OCR improvement

Multi-language support

⚠️ Disclaimer

This system is an AI-based educational project and not a medical diagnostic tool.
Always consult a certified medical professional for accurate diagnosis and treatment.

👩‍💻 Author

Suvarna M
B.Tech Computer Science Engineering
Machine Learning Honours
ISRO IISU Research Intern
IEEE Chair
