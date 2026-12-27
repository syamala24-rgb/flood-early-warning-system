import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib

np.random.seed(42)
n = 1500
rainfall = np.random.uniform(0, 180, n)
river_level = np.random.uniform(1.0, 9.5, n)
soil_moisture = np.random.uniform(20, 100, n)

risk_index = (rainfall * 0.4) + (river_level * 8.0) + (soil_moisture * 0.3)
labels = np.where(risk_index > 105, 2, np.where(risk_index > 70, 1, 0))

df = pd.DataFrame({'rainfall': rainfall, 'river_level': river_level, 'soil_moisture': soil_moisture, 'risk': labels})
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(df[['rainfall', 'river_level', 'soil_moisture']], df['risk'])
joblib.dump(model, 'flood_model.pkl')
print('Model trained successfully!')
