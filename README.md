# 🌊 AI-Based Flood Prediction & Early Warning System

**Team VIGNAJITH** (Team #32 | Idea #M29)  
*Dept. of Electronics & Communication Engineering (ECE), Swarnandhra College of Engineering & Technology (SCET)*

An intelligent, low-cost, offline-capable real-time flood prediction and early warning command center built to transform disaster management from **reactive rescue to proactive evacuation** 6–24 hours before flash floods strike.

---

## 🚨 Problem Statement
Traditional flood alerts often reach rural and low-lying communities **too late**, rely heavily on smartphone apps or continuous internet connectivity, and fail when power and cellular networks go down during extreme storms.

## 💡 Our Solution
We engineered a **2-tier hybrid early warning system** combining real-time satellite weather telemetry, dual-stage AI forecasting, and offline-ready last-mile alerts:
- **6–24 Hour Advance Forecasting** using rainfall intensity, river water levels, and soil saturation.
- **Zero-Internet Last-Mile Alerts** using solar-powered ESP32 + LoRa Mesh acoustic sirens (110 dB).
- **Multilingual Accessibility** with automated **Telugu, Hindi, and English** voice evacuation warnings for rural and elderly citizens.

---

## ✨ Key Features

- 🗺️ **Dynamic WebGIS Inundation Map (`Leaflet.js` + `OpenStreetMap`)**  
  Interactive map supporting click-to-relocate basin monitoring, 5 km geo-fenced flood-prone zones, safe relief camps, NDRF staging pins, and safest evacuation routes.
- 📡 **Real-Time Weather Sync (`Open-Meteo API`)**  
  Fetches live precipitation and soil moisture (`0_to_1cm`) directly for any selected river basin coordinates (Krishna, Godavari, Narsapur Delta, Musi, Tungabhadra, Nagavali, or any custom pin).
- 📊 **24-Hour Surge Hydrograph (`Chart.js`)**  
  Compares current water levels against the AI-predicted 6-hour crest and the `7.2 m` critical danger threshold.
- 🎛️ **What-If Cloudburst Simulator**  
  Interactive sliders for rainfall (`mm/hr`), river level (`m`), and soil saturation (`%`) to simulate extreme flash flood events live.
- 🔊 **Browser-Native Acoustic Siren (`Web Audio API`)**  
  Generates a hardware-style 110 dB sawtooth emergency siren (`600 Hz – 1150 Hz`) directly in the browser without external `.mp3` dependencies.
- 🗣️ **Multilingual Voice IVR (`Web Speech API`)**  
  Automatically broadcasts clear evacuation instructions sequentially in **Telugu (`te-IN`)**, **Hindi (`hi-IN`)**, and **English (`en-IN`)**.
- 📲 **Geo-Fenced Broadcast & Custom SMS Dispatch (`Fast2SMS API`)**  
  Dispatches emergency alerts to registered 5 km prone-zone contacts as well as manually entered mobile numbers for instant live testing.

---

## 🧠 Tech Stack & Architecture

| Layer | Technologies Used |
| :--- | :--- |
| **Frontend & UI** | HTML5, CSS3, Vanilla JavaScript (Dark-Mode Command Center) |
| **Mapping & Visualization** | Leaflet.js, OpenStreetMap, Chart.js |
| **Live Telemetry Data** | Open-Meteo REST API |
| **AI / ML Modeling** | Dual-Stage Hybrid **LSTM** (time-series crest lag) + **XGBoost** (terrain risk tier) |
| **Alert & Audio Engines** | Web Audio API (Siren), Web Speech API (TE/HI/EN Voice), Fast2SMS Gateway |
| **Field Hardware Concept** | Solar-powered ESP32 Edge Nodes (~₹2,200/node), Ultrasonic Level Sensor, Rain Gauge, LoRa Mesh (14-day battery backup) |
| **Deployment & Tools** | Visual Studio Code, GitHub Pages, Netlify |

---

## ⚡ How to Run Locally
To run: https://shiny-palmier-167dec.netlify.app

1. Clone or download this repository:
   ```bash
   git clone [https://github.com/Venkatanagireddy2271/flood-early-warning-system.git](https://github.com/Venkatanagireddy2271/flood-early-warning-system.git)
