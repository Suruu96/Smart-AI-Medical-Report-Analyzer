import pandas as pd
import numpy as np
import random

data = []

for i in range(1000):

    hemoglobin = np.random.uniform(8, 17)
    wbc = np.random.uniform(3000, 15000)
    platelet = np.random.uniform(50000, 500000)
    bilirubin = np.random.uniform(0.1, 3.5)
    cd4 = np.random.uniform(200, 1600)
    
    hiv = random.choice([0, 1])
    hbsag = random.choice([0, 1])
    hcv = random.choice([0, 1])
    
    # Disease Logic
    if platelet < 100000 and wbc < 4000:
        diagnosis = "Dengue"
    elif bilirubin > 2.0 and hbsag == 1:
        diagnosis = "Hepatitis"
    elif hiv == 1 and cd4 < 500:
        diagnosis = "HIV"
    elif hemoglobin < 10:
        diagnosis = "Anemia"
    else:
        diagnosis = "Healthy"
    
    data.append([hemoglobin, wbc, platelet, bilirubin, cd4, hiv, hbsag, hcv, diagnosis])

columns = ["Hemoglobin", "WBC", "Platelet", "Bilirubin", "CD4", "HIV", "HBsAg", "HCV", "Diagnosis"]

df = pd.DataFrame(data, columns=columns)

df.to_csv("synthetic_blood_dataset.csv", index=False)

print("Dataset Created Successfully!")