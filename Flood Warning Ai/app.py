from fastapi import FastAPI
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