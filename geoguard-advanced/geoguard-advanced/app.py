from datetime import datetime
import html
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

from utils.db import get_conn, init_db
from utils.physics import EVACUATION_ROUTES, HOTSPOTS, VOICE_MESSAGES, compute_risk_score

init_db()

st.set_page_config(
    page_title="GeoGuard Advanced — NER Landslide EWS",
    page_icon="⛰️",
    layout="wide",
    initial_sidebar_state="expanded",
)

LEVEL_COLORS = {
    "RED": "#EF4444",
    "ORANGE": "#F59E0B",
    "YELLOW": "#EAB308",
    "GREEN": "#10B981",
}

if "offline_mode" not in st.session_state:
    st.session_state.offline_mode = False

st.sidebar.title("⛰️ GeoGuard Advanced")
st.sidebar.caption("Physics-Informed NER Landslide EWS")
role = st.sidebar.selectbox("User Role", ["Authority", "Admin", "Public User"])
st.session_state.offline_mode = st.sidebar.toggle("Offline Mode (Queue Telemetry)", value=st.session_state.offline_mode)

if role == "Public User":
    pages = ["Overview & Risk Map", "Intelligent Evacuation", "AI Voice Assistant"]
elif role == "Admin":
    pages = [
        "Overview & Risk Map",
        "Live Rainfall Monitoring",
        "Advanced AI Prediction",
        "IoT Sensor Dashboard",
        "Landslide Simulation Mode",
        "Satellite Comparison",
        "Emergency Command Center",
        "Intelligent Evacuation",
        "AI Voice Assistant",
        "Reports & Offline Sync",
    ]
else:
    pages = [
        "Overview & Risk Map",
        "Live Rainfall Monitoring",
        "Advanced AI Prediction",
        "IoT Sensor Dashboard",
        "Emergency Command Center",
        "Intelligent Evacuation",
        "AI Voice Assistant",
        "Reports & Offline Sync",
    ]

page = st.sidebar.radio("Navigation", pages)
st.sidebar.divider()
st.sidebar.caption("Live: SQLite DB, physics FoS, CSV reports, browser voice.
Simulated: IoT feeds, SMS/CAP, satellite images.")


def load_telemetry():
    conn = get_conn()
    df = pd.read_sql_query("SELECT * FROM telemetry ORDER BY timestamp DESC", conn)
    conn.close()
    return df


def load_alerts():
    conn = get_conn()
    df = pd.read_sql_query("SELECT * FROM alerts ORDER BY id DESC", conn)
    conn.close()
    return df


def load_sensors():
    conn = get_conn()
    df = pd.read_sql_query("SELECT * FROM sensors ORDER BY sensor_id ASC", conn)
    conn.close()
    return df


# ---------------- 1. OVERVIEW & RISK MAP ----------------
if page == "Overview & Risk Map":
    st.title("GeoGuard — Regional Risk Overview")
    st.caption(f"Role: **{role}** | Network: **{'Offline Queue Active' if st.session_state.offline_mode else 'Online (Local SQLite Synced)'}**")

    rows = []
    for name, cfg in HOTSPOTS.items():
        res = compute_risk_score(
            cfg["slope"], cfg["rain_72h"], cfg["velocity"], cfg["saturation"], cfg["tilt"], cfg["cohesion"], cfg["depth"]
        )
        rows.append(
            {
                "Corridor": name,
                "lat": cfg["lat"],
                "lon": cfg["lon"],
                "Slope (°)": cfg["slope"],
                "72h Rain (mm)": cfg["rain_72h"],
                "Saturation (%)": cfg["saturation"],
                "FoS": res["fos"],
                "Risk Score": res["risk_score"],
                "Level": res["level"],
            }
        )
    df = pd.DataFrame(rows)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Monitored Corridors", len(df))
    c2.metric("Critical (RED)", int((df["Level"] == "RED").sum()))
    c3.metric("Avg Risk Score", f"{df['Risk Score'].mean():.1f}")
    c4.metric("Lowest FoS", f"{df['FoS'].min():.2f}")

    fig_map = px.scatter_mapbox(
        df,
        lat="lat",
        lon="lon",
        color="Level",
        size="Risk Score",
        hover_name="Corridor",
        hover_data=["FoS", "Risk Score", "72h Rain (mm)", "Saturation (%)"],
        color_discrete_map=LEVEL_COLORS,
        zoom=5.2,
        center={"lat": 26.4, "lon": 91.5},
        mapbox_style="open-street-map",
        height=400,
    )
    fig_map.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0})
    st.plotly_chart(fig_map, use_container_width=True)
    st.dataframe(df.drop(columns=["lat", "lon"]), use_container_width=True, hide_index=True)

# ---------------- 2. LIVE RAINFALL MONITORING ----------------
elif page == "Live Rainfall Monitoring":
    st.title("Live Rainfall Monitoring")
    st.caption("Hourly, 24-hour, and 72-hour rainfall accumulation with threshold alerts (simulated feed)")

    tdf = load_telemetry()
    corridor = st.selectbox("Select Corridor", list(HOTSPOTS.keys()))
    cdf = tdf[tdf["corridor"] == corridor].sort_values("timestamp")
    latest = cdf.iloc[-1]

    c1, c2, c3 = st.columns(3)
    c1.metric("1-Hour Rainfall", f"{latest['rain_1h_mm']:.1f} mm")
    c2.metric("24-Hour Rainfall", f"{latest['rain_24h_mm']:.1f} mm")
    c3.metric("72-Hour Rainfall", f"{latest['rain_72h_mm']:.1f} mm", delta="Threshold: 150 mm")

    if latest["rain_72h_mm"] >= 150:
        st.error(f"THRESHOLD BREACHED: {corridor} exceeded 150 mm over 72 hours.")
    elif latest["rain_72h_mm"] >= 100:
        st.warning(f"WATCH: {corridor} is approaching the 150 mm 72-hour threshold.")
    else:
        st.success(f"NORMAL: {corridor} rainfall is below alert thresholds.")

    fig_rain = px.line(
        cdf,
        x="timestamp",
        y=["rain_1h_mm", "rain_24h_mm", "rain_72h_mm"],
        title=f"Rainfall Accumulation Trend — {corridor}",
    )
    st.plotly_chart(fig_rain, use_container_width=True)

# ---------------- 3. ADVANCED AI PREDICTION ----------------
elif page == "Advanced AI Prediction":
    st.title("Advanced AI Prediction & Explainable AI (XAI)")
    st.write("Physics-informed Infinite Slope Factor of Safety ($F_s$) combined with weighted risk contributions.")

    preset = st.selectbox("Corridor Preset", list(HOTSPOTS.keys()))
    p = HOTSPOTS[preset]

    col_in, col_out = st.columns([1, 1])
    with col_in:
        slope = st.slider("Slope Angle (°)", 10.0, 60.0, float(p["slope"]), 0.5)
        rain_72 = st.slider("72-Hour Rainfall (mm)", 0.0, 300.0, float(p["rain_72h"]), 5.0)
        sat = st.slider("Soil Saturation (%)", 0.0, 100.0, float(p["saturation"]), 1.0)
        vel = st.slider("InSAR Ground Creep (mm/yr)", 0.0, 30.0, float(p["velocity"]), 0.5)
        tilt = st.slider("MEMS Ground Tilt (°)", 0.0, 3.0, float(p["tilt"]), 0.05)

    res = compute_risk_score(slope, rain_72, vel, sat, tilt, p["cohesion"], p["depth"])

    with col_out:
        gauge = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=res["risk_score"],
                title={"text": f"Risk Score — {res['level']} ({res['probability_pct']}% prob.)"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": LEVEL_COLORS[res["level"]]},
                    "steps": [
                        {"range": [0, 30], "color": "rgba(16,185,129,0.2)"},
                        {"range": [30, 55], "color": "rgba(234,179,8,0.2)"},
                        {"range": [55, 75], "color": "rgba(245,158,11,0.2)"},
                        {"range": [75, 100], "color": "rgba(239,68,68,0.2)"},
                    ],
                },
            )
        )
        gauge.update_layout(height=250, margin={"t": 40, "b": 10, "l": 20, "r": 20})
        st.plotly_chart(gauge, use_container_width=True)
        st.metric("Factor of Safety (FoS)", res["fos"])

    contrib_df = pd.DataFrame(
        {"Feature": list(res["contributions"].keys()), "Risk Contribution": list(res["contributions"].values())}
    )
    fig_xai = px.bar(contrib_df, x="Risk Contribution", y="Feature", orientation="h", title="SHAP-Style Factor Contributions")
    st.plotly_chart(fig_xai, use_container_width=True)
    st.info(f"**Primary Drivers:** {', '.join(res['drivers'])}

**Action:** {res['action']}")

# ---------------- 4. IOT SENSOR DASHBOARD ----------------
elif page == "IoT Sensor Dashboard":
    st.title("IoT Sensor Health & Telemetry Dashboard")
    st.caption("Rain gauges, soil moisture, MEMS tilt, and vibration nodes (simulated telemetry stored in SQLite)")

    sdf = load_sensors()
    st.subheader("Sensor Fleet Health")
    st.dataframe(sdf, use_container_width=True, hide_index=True)

    corridor = st.selectbox("Simulate Incoming Reading For", list(HOTSPOTS.keys()))
    if st.button("Push Simulated Sensor Packet", type="primary"):
        base = HOTSPOTS[corridor]
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        r1 = round(float(np.clip(base["rain_1h"] + np.random.normal(0, 4), 0.5, 50)), 1)
        r24 = round(float(np.clip(base["rain_24h"] + np.random.normal(0, 12), 5, 220)), 1)
        r72 = round(float(np.clip(base["rain_72h"] + np.random.normal(0, 18), 10, 320)), 1)
        sat = round(float(np.clip(base["saturation"] + np.random.normal(0, 5), 10, 100)), 1)
        tilt = round(float(np.clip(base["tilt"] + np.random.normal(0, 0.25), 0.05, 3.5)), 2)
        vib = round(float(np.clip(base["vibration"] + np.random.normal(0, 0.5), 0.1, 10.0)), 2)
        vel = round(float(np.clip(base["velocity"] + np.random.normal(0, 2.0), 0, 30)), 1)
        res = compute_risk_score(base["slope"], r72, vel, sat, tilt, base["cohesion"], base["depth"])

        synced_flag = 0 if st.session_state.offline_mode else 1
        conn = get_conn()
        conn.execute(
            """
            INSERT INTO telemetry (
                timestamp, corridor, rain_1h_mm, rain_24h_mm, rain_72h_mm,
                saturation_pct, tilt_deg, vibration_mm_s, creep_mm_yr, fos, risk_score, level, synced
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (now_str, corridor, r1, r24, r72, sat, tilt, vib, vel, res["fos"], res["risk_score"], res["level"], synced_flag),
        )
        if res["level"] in ("ORANGE", "RED"):
            conn.execute(
                "INSERT INTO alerts (timestamp, corridor, level, risk_score, channel, message, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (now_str, corridor, res["level"], res["risk_score"], "Auto-Threshold", res["action"], "ACTIVE"),
            )
        conn.commit()
        conn.close()
        st.success(f"Saved packet for {corridor} (Risk: {res['risk_score']}, {res['level']}, {'Queued Offline' if not synced_flag else 'Synced'}).")

    tdf = load_telemetry().head(20)
    st.dataframe(tdf, use_container_width=True, hide_index=True)

# ---------------- 5. LANDSLIDE SIMULATION MODE ----------------
elif page == "Landslide Simulation Mode":
    st.title("Landslide Stress-Test Simulation Mode")
    st.write("Trigger a synthetic cloudburst scenario to test automatic alert generation.")

    target = st.selectbox("Corridor to Stress-Test", list(HOTSPOTS.keys()))
    intensity = st.select_slider("Scenario Severity", ["Moderate Monsoon", "Heavy Storm", "Extreme Cloudburst"], value="Heavy Storm")

    if st.button("Run Simulation", type="primary"):
        mult = {"Moderate Monsoon": 1.1, "Heavy Storm": 1.45, "Extreme Cloudburst": 1.85}[intensity]
        base = HOTSPOTS[target]
        r72 = min(base["rain_72h"] * mult, 300.0)
        sat = min(base["saturation"] * mult, 99.0)
        tilt = min(base["tilt"] * mult, 2.9)
        vel = min(base["velocity"] * mult, 29.0)
        res = compute_risk_score(base["slope"], r72, vel, sat, tilt, base["cohesion"], base["depth"])

        st.error(f"Simulation Result: **{res['level']}** | Risk Score: **{res['risk_score']}** | FoS: **{res['fos']}**")
        st.write("**Drivers:** " + ", ".join(res["drivers"]))
        st.info(f"**Automated Response:** {res['action']}")

# ---------------- 6. SATELLITE COMPARISON ----------------
elif page == "Satellite Comparison":
    st.title("Satellite Image Comparison (Change Detection Demo)")
    st.caption("Simulated Sentinel-1 SAR / optical vegetation-loss comparison panel for prototype demonstration.")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Before Monsoon (Baseline)")
        base_grid = np.clip(np.random.normal(0.75, 0.08, (20, 20)), 0.3, 1.0)
        st.plotly_chart(px.imshow(base_grid, color_continuous_scale="Greens", title="NDVI / Slope Stability Index"), use_container_width=True)
    with col2:
        st.subheader("After Heavy Rain (Change Detected)")
        after_grid = base_grid.copy()
        after_grid[6:13, 8:14] -= 0.45
        st.plotly_chart(px.imshow(after_grid, color_continuous_scale="RdYlGn", title="Post-Rain Displacement Zone"), use_container_width=True)

# ---------------- 7. EMERGENCY COMMAND CENTER ----------------
elif page == "Emergency Command Center":
    st.title("Emergency Command Center")
    st.caption("Authority warning management, SMS/CAP simulation log, and response coordination")

    with st.form("alert_form"):
        c1, c2, c3 = st.columns(3)
        corridor = c1.selectbox("Corridor", list(HOTSPOTS.keys()))
        level = c2.selectbox("Alert Tier", ["RED", "ORANGE", "YELLOW", "GREEN"])
        channel = c3.selectbox("Channel", ["CAP / SMS (Simulated)", "WhatsApp / Siren", "SDMA Dashboard"])
        msg = st.text_input("Warning Message", "Restrict heavy traffic and deploy PWD clearance team immediately.")
        if st.form_submit_button("Dispatch Warning"):
            conn = get_conn()
            conn.execute(
                "INSERT INTO alerts (timestamp, corridor, level, risk_score, channel, message, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), corridor, level, 85.0 if level == "RED" else 50.0, channel, msg, "ACTIVE"),
            )
            conn.commit()
            conn.close()
            st.success(f"Logged {level} warning dispatch for {corridor}.")

    adf = load_alerts()
    st.subheader("Active & Historical Dispatches")
    st.dataframe(adf, use_container_width=True, hide_index=True)

# ---------------- 8. INTELLIGENT EVACUATION ----------------
elif page == "Intelligent Evacuation":
    st.title("Intelligent Evacuation & Safer-Route Selection")
    corridor = st.selectbox("Current Corridor / Location", list(HOTSPOTS.keys()))
    routes = EVACUATION_ROUTES[corridor]
    st.dataframe(pd.DataFrame(routes), use_container_width=True, hide_index=True)
    safer = [r for r in routes if "Recommended" in r["status"] or "Open" in r["status"]][0]
    st.success(f"**Suggested Safer Route:** {safer['route']} ({safer['distance_km']} km, est. {safer['eta_min']} min)")

# ---------------- 9. AI VOICE ASSISTANT ----------------
elif page == "AI Voice Assistant":
    st.title("Multilingual AI Voice Assistant")
    st.caption("Spoken warnings in English, Telugu, and Hindi for accessible, voice-guided evacuation (uses browser Web Speech API).")

    lang = st.selectbox("Language", ["English", "Telugu", "Hindi"])
    corridor = st.selectbox("Corridor", list(HOTSPOTS.keys()))
    level = st.selectbox("Alert Level", ["RED", "ORANGE", "YELLOW", "GREEN"])
    safer_route = EVACUATION_ROUTES[corridor][-1]["route"]
    spoken_text = VOICE_MESSAGES[lang][level].format(corridor=corridor, route=safer_route)

    st.text_area("Generated Voice Script", spoken_text, height=110)
    lang_code = {"English": "en-IN", "Telugu": "te-IN", "Hindi": "hi-IN"}[lang]
    safe_js = html.escape(spoken_text).replace("'", "\'")
    components.html(
        f"""
        <button onclick="const u = new SpeechSynthesisUtterance('{safe_js}'); u.lang='{lang_code}'; window.speechSynthesis.cancel(); window.speechSynthesis.speak(u);"
                style="padding:10px 18px;background:#0ea5e9;color:white;border:none;border-radius:8px;font-weight:bold;cursor:pointer;">
            🔊 Play Voice Warning ({lang})
        </button>
        """,
        height=60,
    )

# ---------------- 10. REPORTS & OFFLINE SYNC ----------------
elif page == "Reports & Offline Sync":
    st.title("Historical Reports & Offline Sync Queue")
    tdf = load_telemetry()
    queued = int((tdf["synced"] == 0).sum())
    c1, c2 = st.columns(2)
    c1.metric("Total SQLite Records", len(tdf))
    c2.metric("Pending Offline Sync Records", queued)

    if queued > 0 and st.button("Sync Queued Offline Records Now", type="primary"):
        conn = get_conn()
        conn.execute("UPDATE telemetry SET synced = 1 WHERE synced = 0")
        conn.commit()
        conn.close()
        st.success(f"Synced {queued} queued record(s) to local database.")
        tdf = load_telemetry()

    st.dataframe(tdf.head(50), use_container_width=True, hide_index=True)
    st.download_button(
        "Download Full Rainfall & Risk Report (CSV)",
        data=tdf.to_csv(index=False).encode("utf-8"),
        file_name="geoguard_advanced_report.csv",
        mime="text/csv",
    )
