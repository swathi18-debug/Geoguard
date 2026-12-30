import numpy as np

HOTSPOTS = {
    "NH-10 Sevoke Curve (Sikkim–Bengal)": {
        "lat": 26.89,
        "lon": 88.47,
        "slope": 42.0,
        "rain_1h": 18.5,
        "rain_24h": 92.0,
        "rain_72h": 195.0,
        "saturation": 82.0,
        "velocity": 14.5,
        "tilt": 1.7,
        "vibration": 4.2,
        "cohesion": 11.5,
        "depth": 2.2,
    },
    "Shillong–Silchar Corridor (Meghalaya)": {
        "lat": 25.57,
        "lon": 91.88,
        "slope": 35.0,
        "rain_1h": 9.2,
        "rain_24h": 54.0,
        "rain_72h": 135.0,
        "saturation": 68.0,
        "velocity": 7.2,
        "tilt": 0.9,
        "vibration": 2.1,
        "cohesion": 13.0,
        "depth": 2.0,
    },
    "NH-52A Itanagar Cut (Arunachal Pradesh)": {
        "lat": 27.08,
        "lon": 93.60,
        "slope": 31.0,
        "rain_1h": 3.4,
        "rain_24h": 28.0,
        "rain_72h": 78.0,
        "saturation": 49.0,
        "velocity": 2.8,
        "tilt": 0.4,
        "vibration": 0.9,
        "cohesion": 14.5,
        "depth": 1.8,
    },
}

EVACUATION_ROUTES = {
    "NH-10 Sevoke Curve (Sikkim–Bengal)": [
        {"route": "Primary NH-10 (Sevoke → Kalimpong)", "distance_km": 42.5, "status": "Avoid (RED Zone)", "eta_min": 110},
        {"route": "Safer Detour (Gorubathan → Lava → Algarah)", "distance_km": 58.2, "status": "Recommended (Low Risk)", "eta_min": 135},
    ],
    "Shillong–Silchar Corridor (Meghalaya)": [
        {"route": "Primary NH-06 (Jowai → Sonapur Tunnel)", "distance_km": 68.0, "status": "Caution (YELLOW Zone)", "eta_min": 140},
        {"route": "Safer Alternate (Nongstoin → Rani → Guwahati Bypass)", "distance_km": 84.5, "status": "Recommended (Low Risk)", "eta_min": 165},
    ],
    "NH-52A Itanagar Cut (Arunachal Pradesh)": [
        {"route": "Primary NH-415 (Itanagar → Banderdewa)", "distance_km": 24.0, "status": "Open (GREEN Zone)", "eta_min": 45},
        {"route": "Backup Route (Naharlagun → Gumto Relief Track)", "distance_km": 31.5, "status": "Standby", "eta_min": 60},
    ],
}

VOICE_MESSAGES = {
    "English": {
        "RED": "Emergency warning from GeoGuard. High landslide risk detected at {corridor}. Please move immediately via {route}.",
        "ORANGE": "Warning from GeoGuard. Elevated slope risk at {corridor}. Avoid heavy travel and stay alert.",
        "YELLOW": "Advisory from GeoGuard. Moderate rainfall risk at {corridor}. Monitor updates.",
        "GREEN": "GeoGuard status update. {corridor} is currently safe for normal travel.",
    },
    "Telugu": {
        "RED": "జియో గార్డ్ అత్యవసర హెచ్చరిక. {corridor} వద్ద కొండచరియలు విరిగిపడే ప్రమాదం ఎక్కువగా ఉంది. దయచేసి వెంటనే {route} మార్గం ద్వారా సురక్షిత ప్రాంతానికి వెళ్లండి.",
        "ORANGE": "జియో గార్డ్ హెచ్చరిక. {corridor} వద్ద వర్షపాతం వల్ల ప్రమాదం పెరిగింది. అప్రమత్తంగా ఉండండి.",
        "YELLOW": "జియో గార్డ్ సూచన. {corridor} వద్ద మధ్యస్థ ప్రమాదం ఉంది. తదుపరి సమాచారం గమనించండి.",
        "GREEN": "జియో గార్డ్ సమాచారం. {corridor} ప్రస్తుతం ప్రయాణానికి సురక్షితంగా ఉంది.",
    },
    "Hindi": {
        "RED": "जियो गार्ड आपातकालीन चेतावनी। {corridor} पर भूस्खलन का गंभीर खतरा है। कृपया तुरंत {route} मार्ग से सुरक्षित स्थान पर जाएं।",
        "ORANGE": "जियो गार्ड चेतावनी। {corridor} पर भारी बारिश के कारण खतरा बढ़ गया है। सतर्क रहें।",
        "YELLOW": "जियो गार्ड सूचना। {corridor} पर मध्यम खतरा है। अपडेट देखते रहें।",
        "GREEN": "जियो गार्ड स्थिति। {corridor} अभी सामान्य यात्रा के लिए सुरक्षित है।",
    },
}


def calculate_fos(
    slope_deg: float,
    saturation_pct: float,
    cohesion_kpa: float = 12.0,
    depth_m: float = 2.0,
    phi_deg: float = 25.0,
) -> float:
    gamma = 18.0
    gamma_w = 9.81
    rad_slope = np.radians(slope_deg)
    rad_phi = np.radians(phi_deg)
    m = np.clip(saturation_pct / 100.0, 0.0, 1.0)
    numerator = cohesion_kpa + (gamma - gamma_w * m) * depth_m * (np.cos(rad_slope) ** 2) * np.tan(rad_phi)
    denominator = gamma * depth_m * np.sin(rad_slope) * np.cos(rad_slope)
    return float(numerator / max(denominator, 1e-5))


def compute_risk_score(
    slope_deg: float,
    rain_72h_mm: float,
    velocity_mm_yr: float,
    saturation_pct: float,
    tilt_deg: float = 0.8,
    cohesion_kpa: float = 12.0,
    depth_m: float = 2.0,
) -> dict:
    fos = calculate_fos(slope_deg, saturation_pct, cohesion_kpa, depth_m)

    f_slope = float(np.clip(slope_deg / 60.0, 0.0, 1.0))
    f_rain = float(np.clip(rain_72h_mm / 300.0, 0.0, 1.0))
    f_vel = float(np.clip(velocity_mm_yr / 30.0, 0.0, 1.0))
    f_sat = float(np.clip(saturation_pct / 100.0, 0.0, 1.0))
    f_tilt = float(np.clip(tilt_deg / 3.0, 0.0, 1.0))

    weights = {
        "Slope Angle": round(f_slope * 20, 1),
        "72h Rainfall": round(f_rain * 30, 1),
        "InSAR Creep": round(f_vel * 20, 1),
        "Soil Saturation": round(f_sat * 15, 1),
        "MEMS Tilt": round(f_tilt * 15, 1),
    }

    score = sum(weights.values())
    if fos <= 1.0 or tilt_deg >= 1.5:
        score = max(score, 85.0)
    score = round(float(np.clip(score, 0.0, 100.0)), 1)

    if score > 75 or fos <= 1.0:
        level = "RED"
        action = "CRITICAL: Trigger CAP SMS broadcast, arm roadside sirens, and evacuate corridor."
    elif score > 55:
        level = "ORANGE"
        action = "WARNING: Alert BRO/PWD response teams and prepare safer-route diversions."
    elif score > 30:
        level = "YELLOW"
        action = "ADVISORY: Push slope-monitoring update to local SDMA officers."
    else:
        level = "GREEN"
        action = "NORMAL: Continue routine telemetry polling."

    drivers = []
    if saturation_pct >= 75:
        drivers.append(f"High soil saturation ({saturation_pct:.0f}%)")
    if rain_72h_mm >= 150:
        drivers.append(f"Heavy 72-hour rainfall ({rain_72h_mm:.0f} mm)")
    if velocity_mm_yr >= 10:
        drivers.append(f"Accelerated ground creep ({velocity_mm_yr:.1f} mm/yr)")
    if tilt_deg >= 1.5:
        drivers.append(f"Critical MEMS tilt spike ({tilt_deg:.2f}°)")
    if fos <= 1.0:
        drivers.append(f"Physical stability threshold breached (FoS = {fos:.2f})")
    if not drivers:
        drivers.append("All parameters within nominal safety bounds.")

    return {
        "risk_score": score,
        "probability_pct": round(min(score * 0.96, 99.0), 1),
        "fos": round(fos, 2),
        "level": level,
        "action": action,
        "drivers": drivers,
        "contributions": weights,
    }
