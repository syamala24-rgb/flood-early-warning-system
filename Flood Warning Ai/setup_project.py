import os

# 1. Create project directories
os.makedirs("flood-warning-ai/static", exist_ok=True)

# 2. train_model.py (Random Forest ML Model)
train_model_code = """import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib

np.random.seed(42)
n = 1500
rainfall = np.random.uniform(0, 180, n)       # mm/hr
river_level = np.random.uniform(1.0, 9.5, n)  # meters
soil_moisture = np.random.uniform(20, 100, n) # percentage

risk_index = (rainfall * 0.4) + (river_level * 8.0) + (soil_moisture * 0.3)
labels = np.where(risk_index > 105, 2, np.where(risk_index > 70, 1, 0))

df = pd.DataFrame({
    "rainfall": rainfall,
    "river_level": river_level,
    "soil_moisture": soil_moisture,
    "risk": labels
})

X = df[["rainfall", "river_level", "soil_moisture"]]
y = df["risk"]

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X, y)

joblib.dump(model, "flood_model.pkl")
print("Success: flood_model.pkl trained and saved!")
"""

# 3. app.py (FastAPI Backend + Open-Meteo Live Weather)
app_code = """from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import joblib
import numpy as np
import httpx

app = FastAPI()
model = joblib.load("flood_model.pkl")

class SensorInput(BaseModel):
    rainfall: float
    river_level: float
    soil_moisture: float

@app.post("/api/predict")
def predict_flood(data: SensorInput):
    features = np.array([[data.rainfall, data.river_level, data.soil_moisture]])
    pred_class = int(model.predict(features)[0])
    probs = model.predict_proba(features)[0]

    flood_prob = round((probs[1] + probs[2]) * 100, 1) if len(probs) > 2 else round(probs[-1] * 100, 1)
    status_map = {0: "SAFE", 1: "WATCH", 2: "CRITICAL"}

    return {
        "status": status_map[pred_class],
        "flood_probability": flood_prob,
        "predicted_6hr_level": round(data.river_level + (data.rainfall * 0.015), 2)
    }

@app.get("/api/live-weather")
async def get_live_weather(lat: float = 16.5062, lon: float = 80.6480):
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=precipitation,soil_moisture_0_to_1cm"
    async with httpx.AsyncClient() as client:
        res = await client.get(url)
        return res.json()

app.mount("/", StaticFiles(directory="static", html=True), name="static")
"""

# 4. requirements.txt
requirements_code = """fastapi
uvicorn
scikit-learn
pandas
joblib
numpy
httpx
"""

# 5. static/index.html (Interactive WebGIS Dashboard + Simulator)
html_code = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AI Flood Prediction & Early Warning System</title>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <style>
    * { box-sizing: border-box; font-family: 'Segoe UI', sans-serif; }
    body { margin: 0; background: #0b132b; color: #f8fafc; }
    header { background: #1c2541; padding: 16px 24px; display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #3a86ff; }
    header h1 { margin: 0; font-size: 1.3rem; color: #38bdf8; }
    .badge { padding: 6px 14px; border-radius: 20px; font-weight: bold; font-size: 0.9rem; }
    .SAFE { background: #16a34a; color: white; }
    .WATCH { background: #eab308; color: #0f172a; }
    .CRITICAL { background: #dc2626; color: white; animation: pulse 1s infinite; }
    @keyframes pulse { 50% { opacity: 0.6; } }
    .container { padding: 20px; max-width: 1280px; margin: auto; }
    .kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 16px; margin-bottom: 20px; }
    .card { background: #1c2541; padding: 18px; border-radius: 12px; border: 1px solid #334155; }
    .card h3 { margin: 0 0 8px; font-size: 0.85rem; color: #94a3b8; text-transform: uppercase; }
    .card .val { font-size: 1.8rem; font-weight: bold; color: #38bdf8; }
    .grid-2 { display: grid; grid-template-columns: 1fr 1.3fr; gap: 20px; }
    @media (max-width: 850px) { .grid-2 { grid-template-columns: 1fr; } }
    label { display: flex; justify-content: space-between; margin: 12px 0 4px; font-size: 0.9rem; }
    input[type=range] { width: 100%; accent-color: #38bdf8; cursor: pointer; }
    #map { height: 320px; border-radius: 10px; margin-top: 10px; }
    .alert-box { margin-top: 14px; padding: 12px; border-radius: 8px; background: #0f172a; border-left: 4px solid #38bdf8; font-size: 0.9rem; }
    button { background: #2563eb; color: white; border: none; padding: 10px 16px; border-radius: 8px; cursor: pointer; font-weight: 600; margin-top: 10px; }
    button:hover { background: #1d4ed8; }
  </style>
</head>
<body>
  <header>
    <h1>🌊 AI-Based Flood Prediction & Early Warning System</h1>
    <span id="statusBadge" class="badge SAFE">STATUS: SAFE</span>
  </header>

  <div class="container">
    <div class="kpis">
      <div class="card"><h3>River Water Level</h3><div class="val" id="kpiRiver">3.2 m</div></div>
      <div class="card"><h3>Rainfall Intensity</h3><div class="val" id="kpiRain">25 mm/hr</div></div>
      <div class="card"><h3>Soil Moisture</h3><div class="val" id="kpiSoil">45 %</div></div>
      <div class="card"><h3>AI Flood Risk</h3><div class="val" id="kpiProb">12.0 %</div></div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>🎛️ What-If Flood Simulator (Live ML Inference)</h3>
        <label>Rainfall (mm/hr): <span id="rainVal">25</span></label>
        <input type="range" id="rainSlider" min="0" max="180" value="25" oninput="runPrediction()" />

        <label>River Level (meters): <span id="riverVal">3.2</span></label>
        <input type="range" id="riverSlider" min="1" max="9.5" step="0.1" value="3.2" oninput="runPrediction()" />

        <label>Soil Saturation (%): <span id="soilVal">45</span></label>
        <input type="range" id="soilSlider" min="20" max="100" value="45" oninput="runPrediction()" />

        <button onclick="fetchLiveWeather()">📡 Sync Live Open-Meteo Weather</button>

        <div class="alert-box" id="alertText">
          ✅ <strong>Normal Basin Conditions:</strong> No immediate overflow predicted.
        </div>

        <canvas id="surgeChart" style="margin-top: 18px; max-height: 180px;"></canvas>
      </div>

      <div class="card">
        <h3>🗺️ WebGIS Inundation Zone & Evacuation Shelters</h3>
        <div id="map"></div>
      </div>
    </div>
  </div>

  <script>
    // Initialize Leaflet Map (Krishna River / Vijayawada Basin)
    const map = L.map('map').setView([16.5062, 80.6480], 12);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© OpenStreetMap'
    }).addTo(map);

    const floodZone = L.circle([16.5062, 80.6480], {
      color: '#16a34a', fillColor: '#16a34a', fillOpacity: 0.35, radius: 1800
    }).addTo(map).bindPopup("Primary River Basin Monitoring Zone");

    L.marker([16.5190, 80.6650]).addTo(map).bindPopup("🏥 Safe Relief Camp #1 (Elevated School)");
    L.marker([16.4950, 80.6720]).addTo(map).bindPopup("🚑 NDRF Emergency Staging Point");

    // Initialize Chart.js
    const ctx = document.getElementById('surgeChart').getContext('2d');
    const surgeChart = new Chart(ctx, {
      type: 'line',
      data: {
        labels: ['Now', '+3 Hr', '+6 Hr', '+12 Hr', '+24 Hr'],
        datasets: [{
          label: 'Predicted Water Level (m)',
          data: [3.2, 3.4, 3.6, 3.5, 3.3],
          borderColor: '#38bdf8',
          backgroundColor: 'rgba(56, 189, 248, 0.2)',
          fill: true,
          tension: 0.4
        }]
      },
      options: { plugins: { legend: { labels: { color: '#f8fafc' } } }, scales: { x: { ticks: { color: '#94a3b8' } }, y: { ticks: { color: '#94a3b8' } } } }
    });

    async function runPrediction() {
      const rainfall = parseFloat(document.getElementById('rainSlider').value);
      const river_level = parseFloat(document.getElementById('riverSlider').value);
      const soil_moisture = parseFloat(document.getElementById('soilSlider').value);

      document.getElementById('rainVal').innerText = rainfall;
      document.getElementById('riverVal').innerText = river_level;
      document.getElementById('soilVal').innerText = soil_moisture;
      document.getElementById('kpiRain').innerText = rainfall + " mm/hr";
      document.getElementById('kpiRiver').innerText = river_level + " m";
      document.getElementById('kpiSoil').innerText = soil_moisture + " %";

      const res = await fetch('/api/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ rainfall, river_level, soil_moisture })
      });
      const data = await res.json();

      document.getElementById('kpiProb').innerText = data.flood_probability + " %";
      const badge = document.getElementById('statusBadge');
      badge.innerText = "STATUS: " + data.status;
      badge.className = "badge " + data.status;

      const alertBox = document.getElementById('alertText');
      if (data.status === "CRITICAL") {
        floodZone.setStyle({ color: '#dc2626', fillColor: '#dc2626' });
        alertBox.innerHTML = `🚨 <strong>CRITICAL ALERT (Telugu IVR & LoRa Siren Triggered):</strong> "వరద ప్రమాదం! వెంటనే ఎత్తైన సురక్షిత ప్రాంతాలకు తరలివెళ్ళండి." (6-Hr Crest: ${data.predicted_6hr_level}m)`;
      } else if (data.status === "WATCH") {
        floodZone.setStyle({ color: '#eab308', fillColor: '#eab308' });
        alertBox.innerHTML = `⚠️ <strong>WATCH ADVISORY:</strong> Rising upstream runoff detected. Panchayat teams placed on standby.`;
      } else {
        floodZone.setStyle({ color: '#16a34a', fillColor: '#16a34a' });
        alertBox.innerHTML = `✅ <strong>Normal Basin Conditions:</strong> Water levels within safe embankments.`;
      }

      const crest = data.predicted_6hr_level;
      surgeChart.data.datasets[0].data = [river_level, +(river_level + (crest - river_level)*0.5).toFixed(2), crest, +(crest + 0.3).toFixed(2), +(crest - 0.2).toFixed(2)];
      surgeChart.update();
    }

    async function fetchLiveWeather() {
      const res = await fetch('/api/live-weather');
      const data = await res.json();
      if (data.current) {
        document.getElementById('rainSlider').value = Math.round(data.current.precipitation * 10) || 15;
        document.getElementById('soilSlider').value = Math.round((data.current.soil_moisture_0_to_1cm || 0.4) * 100);
        runPrediction();
      }
    }

    runPrediction();
  </script>
</body>
</html>
"""

files = {
    "flood-warning-ai/train_model.py": train_model_code,
    "flood-warning-ai/app.py": app_code,
    "flood-warning-ai/requirements.txt": requirements_code,
    "flood-warning-ai/static/index.html": html_code,
}

for path, content in files.items():
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

print("All project files created inside 'flood-warning-ai/' folder!")