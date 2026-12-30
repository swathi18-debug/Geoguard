import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np

DB_PATH = Path(__file__).resolve().parent.parent / "geoguard.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS telemetry (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            corridor TEXT NOT NULL,
            rain_1h_mm REAL,
            rain_24h_mm REAL,
            rain_72h_mm REAL,
            saturation_pct REAL,
            tilt_deg REAL,
            vibration_mm_s REAL,
            creep_mm_yr REAL,
            fos REAL,
            risk_score REAL,
            level TEXT,
            synced INTEGER DEFAULT 1
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            corridor TEXT NOT NULL,
            level TEXT NOT NULL,
            risk_score REAL,
            channel TEXT,
            message TEXT,
            status TEXT DEFAULT 'ACTIVE'
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS sensors (
            sensor_id TEXT PRIMARY KEY,
            corridor TEXT NOT NULL,
            sensor_type TEXT NOT NULL,
            battery_pct INTEGER,
            last_ping TEXT,
            health TEXT
        )
        """
    )

    # Seed sensors if empty
    cur.execute("SELECT COUNT(*) FROM sensors")
    if cur.fetchone()[0] == 0:
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        seed_sensors = [
            ("SN-NH10-RG1", "NH-10 Sevoke Curve (Sikkim–Bengal)", "Rain Gauge", 92, now_str, "Online"),
            ("SN-NH10-SM1", "NH-10 Sevoke Curve (Sikkim–Bengal)", "Soil Moisture", 64, now_str, "Warning"),
            ("SN-NH10-TL1", "NH-10 Sevoke Curve (Sikkim–Bengal)", "MEMS Tilt", 88, now_str, "Online"),
            ("SN-SHL-RG1", "Shillong–Silchar Corridor (Meghalaya)", "Rain Gauge", 95, now_str, "Online"),
            ("SN-SHL-VB1", "Shillong–Silchar Corridor (Meghalaya)", "Vibration", 79, now_str, "Online"),
            ("SN-NH52-SM1", "NH-52A Itanagar Cut (Arunachal Pradesh)", "Soil Moisture", 41, now_str, "Offline"),
            ("SN-NH52-TL1", "NH-52A Itanagar Cut (Arunachal Pradesh)", "MEMS Tilt", 90, now_str, "Online"),
        ]
        cur.executemany("INSERT INTO sensors VALUES (?, ?, ?, ?, ?, ?)", seed_sensors)

    # Seed historical telemetry if empty
    cur.execute("SELECT COUNT(*) FROM telemetry")
    if cur.fetchone()[0] == 0:
        np.random.seed(7)
        now = datetime.now()
        corridors = [
            ("NH-10 Sevoke Curve (Sikkim–Bengal)", 195.0, 82.0, 14.5, 0.96, 85.0, "RED"),
            ("Shillong–Silchar Corridor (Meghalaya)", 135.0, 68.0, 7.2, 1.32, 54.0, "YELLOW"),
            ("NH-52A Itanagar Cut (Arunachal Pradesh)", 78.0, 49.0, 2.8, 1.65, 29.0, "GREEN"),
        ]
        rows = []
        for i in range(24, 0, -1):
            ts = (now - timedelta(hours=i)).strftime("%Y-%m-%d %H:%M:%S")
            for name, r72, sat, creep, fos, risk, lvl in corridors:
                r1 = round(float(np.clip(np.random.normal(r72 / 24, 3.0), 0.5, 45.0)), 1)
                r24 = round(float(np.clip(r72 * 0.42 + np.random.normal(0, 10), 5, 220)), 1)
                r72_s = round(float(np.clip(r72 + np.random.normal(0, 15), 10, 320)), 1)
                sat_s = round(float(np.clip(sat + np.random.normal(0, 4), 20, 99)), 1)
                tilt = round(float(np.clip(0.4 + (risk / 100) * 1.8 + np.random.normal(0, 0.15), 0.1, 4.0)), 2)
                vib = round(float(np.clip(0.8 + (risk / 100) * 4.5 + np.random.normal(0, 0.4), 0.2, 10.0)), 2)
                risk_s = round(float(np.clip(risk + np.random.normal(0, 5), 5, 99)), 1)
                rows.append((ts, name, r1, r24, r72_s, sat_s, tilt, vib, creep, fos, risk_s, lvl, 1))
        cur.executemany(
            """
            INSERT INTO telemetry (
                timestamp, corridor, rain_1h_mm, rain_24h_mm, rain_72h_mm,
                saturation_pct, tilt_deg, vibration_mm_s, creep_mm_yr, fos, risk_score, level, synced
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )

    # Seed alerts if empty
    cur.execute("SELECT COUNT(*) FROM alerts")
    if cur.fetchone()[0] == 0:
        now = datetime.now()
        seed_alerts = [
            (
                (now - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S"),
                "NH-10 Sevoke Curve (Sikkim–Bengal)",
                "RED",
                85.0,
                "CAP / SMS (Simulated)",
                "Critical slope instability detected. Restrict heavy vehicles and trigger voice evacuation alert.",
                "ACTIVE",
            ),
            (
                (now - timedelta(hours=4)).strftime("%Y-%m-%d %H:%M:%S"),
                "Shillong–Silchar Corridor (Meghalaya)",
                "YELLOW",
                54.0,
                "SDMA Dashboard",
                "72-hour rainfall approaching threshold. Schedule PWD field inspection.",
                "ACTIVE",
            ),
        ]
        cur.executemany(
            "INSERT INTO alerts (timestamp, corridor, level, risk_score, channel, message, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
            seed_alerts,
        )

    conn.commit()
    conn.close()
