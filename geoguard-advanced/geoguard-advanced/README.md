# GeoGuard Advanced — NER Landslide Early Warning & Disaster Management Platform

Complete upgraded prototype integrating **Streamlit + SQLite** with physics-informed AI risk scoring, rainfall monitoring, IoT sensor health tracking, intelligent evacuation routing, emergency command center, multilingual voice alerts (**English, Telugu, Hindi**), satellite change-detection comparison, and offline-ready sync queuing.

## Included Modules
1. **Role-Based Dashboards:** Switch between `Admin`, `Authority`, and `Public User` views in the sidebar.
2. **Live Rainfall Monitoring:** Hourly, 24-hour, and 72-hour rainfall accumulation with threshold alerts.
3. **Advanced AI Prediction:** Factor of Safety (FoS), hybrid probability score, SHAP-style XAI drivers, and trend analytics.
4. **IoT Sensor Dashboard:** Rain gauges, soil moisture, ground tilt, vibration, and sensor health status (`Online` / `Warning` / `Offline`).
5. **Intelligent Evacuation:** Corridor hazard-avoidance routing with safer-route selection and estimated travel distance.
6. **Emergency Command Center:** Authority warning management, automatic alert triggers, SMS/CAP simulation log, and response coordination.
7. **AI Voice Assistant:** Multilingual spoken warnings in **English, Telugu, and Hindi** using browser Web Speech API (zero external API keys required).
8. **Satellite Comparison:** Before/after change-detection comparison view (simulated demo imagery layer).
9. **Landslide Simulation Mode:** Interactive stress-test scenario builder to demonstrate real-time alert escalation.
10. **Offline Sync Queue & Reports:** Local SQLite persistence (`geoguard.db`) with downloadable CSV rainfall and risk reports.

## Live vs. Simulated Note
- **Functional locally:** SQLite persistence, physics-informed risk scoring, threshold alerting, routing logic, CSV exports, and browser speech synthesis.
- **Simulated for demo:** IoT hardware telemetry feeds, SMS/CAP gateway delivery, and commercial satellite imagery.

## Run Locally (macOS)

```bash
cd geoguard-advanced
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Community Cloud
1. Push `geoguard-advanced/` to a new GitHub repository (keep your previous Flask/Streamlit backup untouched).
2. Open [share.streamlit.io](https://share.streamlit.io), select your repo, branch (`main`), and entry point (`app.py`), then click **Deploy**.
