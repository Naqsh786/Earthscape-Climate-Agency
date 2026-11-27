# Dynamic Real-Time Alert Evaluation Engine for EarthScape Climate Agency.

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from backend.db import (
    settings_col,
    alerts_col,
    climate_readings_col,
    live_readings_col,
    job_logs_col,
)

CONFIG_JSON = ROOT_DIR / "pipeline" / "config.json"
ALERTS_CSV = ROOT_DIR / "data" / "alerts.csv"

def get_current_thresholds():
    """Fetches threshold rules dynamically from MongoDB settings, with config.json fallback."""
    thresholds = {
        "temperature_max": 42.0,
        "temperature_min": -5.0,
        "rainfall_max": 100.0,
        "co2_max": 435.0
    }
    try:
        settings_docs = list(settings_col().find({}))
        if settings_docs:
            for doc in settings_docs:
                if doc.get("key") in thresholds:
                    thresholds[doc["key"]] = float(doc.get("value", thresholds[doc["key"]]))
            return thresholds
    except Exception:
        pass

    # Fallback to local config.json
    if CONFIG_JSON.exists():
        try:
            with open(CONFIG_JSON, "r", encoding="utf-8") as f:
                data = json.load(f)
                for k, v in data.items():
                    if k in thresholds:
                        thresholds[k] = float(v)
        except Exception:
            pass

    return thresholds

def evaluate_alerts(custom_thresholds=None, scan_limit=5000):
    print(" EarthScape Dynamic Alert Engine - Evaluating Threshold Rules")

    thresholds = custom_thresholds or get_current_thresholds()
    print(f"[*] Active Alert Thresholds:")
    for k, v in thresholds.items():
        print(f"    - {k:<18}: {v}")

    # Fetch readings to scan (latest readings from climate_readings & live_readings)
    records = []
    try:
        # Pull latest historical records
        records = list(climate_readings_col().find({}, {"_id": 0}).sort("date", -1).limit(scan_limit))
    except Exception:
        pass

    # Fallback to CSV if database empty
    if not records:
        clean_file = ROOT_DIR / "data" / "clean_data.csv"
        if clean_file.exists():
            df = pd.read_csv(clean_file)
            records = df.tail(scan_limit).to_dict(orient="records")

    print(f"[*] Scanning {len(records):,} climate observations against active thresholds...")

    triggered_alerts = []
    now_iso = datetime.now(timezone.utc).isoformat()

    for r in records:
        date_val = str(r.get("date", "Unknown"))
        region = str(r.get("region", "General"))
        temp = float(r.get("temperature", 0.0))
        rain = float(r.get("rainfall", 0.0))
        co2 = float(r.get("co2", 0.0))

        # Rule 1: High Temperature Heatwave
        if temp >= thresholds["temperature_max"]:
            severity = "CRITICAL" if temp >= (thresholds["temperature_max"] + 4.0) else "HIGH"
            triggered_alerts.append({
                "date": date_val,
                "region": region,
                "metric": "temperature",
                "value": temp,
                "rule": f"temperature >= {thresholds['temperature_max']} C",
                "severity": severity,
                "status": "ACTIVE",
                "alert_message": f"Extreme heatwave warning in {region}: {temp:.1f} C recorded.",
                "created_at": now_iso
            })

        # Rule 2: Freezing Frost
        if temp <= thresholds["temperature_min"]:
            triggered_alerts.append({
                "date": date_val,
                "region": region,
                "metric": "temperature",
                "value": temp,
                "rule": f"temperature <= {thresholds['temperature_min']} C",
                "severity": "HIGH",
                "status": "ACTIVE",
                "alert_message": f"Severe frost warning in {region}: {temp:.1f} C recorded.",
                "created_at": now_iso
            })

        # Rule 3: Torrential Rainfall Flood
        if rain >= thresholds["rainfall_max"]:
            severity = "CRITICAL" if rain >= (thresholds["rainfall_max"] + 30.0) else "HIGH"
            triggered_alerts.append({
                "date": date_val,
                "region": region,
                "metric": "rainfall",
                "value": rain,
                "rule": f"rainfall >= {thresholds['rainfall_max']} mm",
                "severity": severity,
                "status": "ACTIVE",
                "alert_message": f"Torrential flood deluge warning in {region}: {rain:.1f} mm recorded.",
                "created_at": now_iso
            })

        # Rule 4: Critical CO2 Ceiling
        if co2 >= thresholds["co2_max"]:
            triggered_alerts.append({
                "date": date_val,
                "region": region,
                "metric": "co2",
                "value": co2,
                "rule": f"co2 >= {thresholds['co2_max']} ppm",
                "severity": "MODERATE",
                "status": "ACTIVE",
                "alert_message": f"Atmospheric greenhouse gas threshold breach in {region}: {co2:.1f} ppm.",
                "created_at": now_iso
            })

    # Save to data/alerts.csv
    alerts_df = pd.DataFrame(triggered_alerts)
    ALERTS_CSV.parent.mkdir(parents=True, exist_ok=True)
    if not alerts_df.empty:
        alerts_df = alerts_df.sort_values(by="date", ascending=False)
        alerts_df.to_csv(ALERTS_CSV, index=False)
    else:
        # Create empty CSV with columns
        pd.DataFrame(columns=["date", "region", "metric", "value", "rule", "severity", "status", "alert_message", "created_at"]).to_csv(ALERTS_CSV, index=False)

    # Store into Atlas alerts collection
    try:
        alerts_col().delete_many({})  # Refresh active alerts
        if triggered_alerts:
            alerts_col().insert_many(triggered_alerts)
        atlas_count = alerts_col().count_documents({})
    except Exception as e:
        atlas_count = len(triggered_alerts)

    print(f"\n[+] Alert Evaluation Complete:")
    print(f"    - Total Alerts Triggered: {len(triggered_alerts):,}")
    print(f"    - Output File:            {ALERTS_CSV}")
    print(f"    - Alerts in MongoDB:      {atlas_count:,}")
    return len(triggered_alerts)

if __name__ == "__main__":
    evaluate_alerts()

