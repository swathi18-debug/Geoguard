# GeoGuard Advanced Prototype

GeoGuard is an expanded browser-based prototype for an AI-assisted landslide risk monitoring and early-warning concept for Northeast India.

## Included modules
- Overview dashboard and regional site summary
- Leaflet GIS map with demo monitored sites and illustrative safe points
- Explainable weighted risk calculator
- IoT sensor network dashboard and sensor-ingest demo API
- Emergency command center with test alerts and acknowledgement
- Browser speech guidance with English, Hindi, Telugu, Bengali and Assamese language selections (voice availability depends on the browser/OS)
- Field observation reporting
- Historical sample trend visualization and CSV export
- Satellite/remote-sensing workflow placeholder
- Data source status and integration roadmap
- Flask backend with local JSON storage

## Run on Windows
1. Install Python 3.10 or later.
2. Open PowerShell in the extracted `GeoGuard_Advanced` folder.
3. Create and activate a virtual environment (optional but recommended):
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
4. Install packages:
   ```powershell
   pip install -r backend\requirements.txt
   ```
5. Start the app:
   ```powershell
   python backend\app.py
   ```
6. Open `http://127.0.0.1:5000` in Chrome or Edge.

## Important limitations
- **DEMO ONLY:** all included site measurements, scores, trends and locations are synthetic illustrative data.
- The risk calculator is a transparent weighted rule-based demonstration, not a trained or calibrated AI/ML model and not a landslide probability.
- No IMD, weather, satellite, DEM, IoT, MQTT, SMS, WhatsApp, public siren, emergency service, or official authority feed is connected.
- Safe points are illustrative and evacuation navigation is not connected to verified roads or live routing. Never use this prototype for real evacuation decisions.
- Leaflet map tiles and Google Fonts require internet access.
- Browser speech synthesis and notifications depend on browser permission and installed voices.
- Offline support is limited to the app's local backend/database when run locally; a complete PWA/service-worker sync system is not included.
- The project is a functional demonstration scaffold, not a production emergency warning system.

## API endpoints
- `GET /api/health`
- `GET /api/dashboard`
- `POST /api/risk`
- `POST /api/reports`
- `POST /api/alerts`
- `POST /api/alerts/<alert_id>/ack`
- `POST /api/sensors/ingest`
- `GET /api/export.csv`
- `GET /api/simulation?rain=100&moisture=70&slope=35`

## Risk score weights
Rainfall 30%, soil moisture 20%, slope 20%, historical susceptibility 15%, land-cover condition 10%, seismic factor 5%.
Thresholds: 0–30 LOW, 31–50 MODERATE, 51–70 HIGH, 71–100 SEVERE.
