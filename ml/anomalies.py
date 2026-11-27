# Machine Learning Module: Climate Anomaly Detection using Isolation Forest & Z-Score.

from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

ROOT_DIR = Path(__file__).resolve().parent.parent
CLEAN_FILE = ROOT_DIR / "data" / "clean_data.csv"
OUTPUT_FILE = ROOT_DIR / "data" / "anomalies.csv"

def detect_climate_anomalies(clean_file=CLEAN_FILE, contamination=0.02):
    print(" EarthScape ML Engine - Anomaly Detection (Isolation Forest & Z-Score)")

    if not clean_file.exists():
        raise FileNotFoundError(f"Cleaned dataset {clean_file} not found.")

    df = pd.read_csv(clean_file)
    df["date"] = pd.to_datetime(df["date"])

    anomaly_records = []
    regions = df["region"].unique()

    for region in regions:
        region_df = df[df["region"] == region].copy()

        # 1. Isolation Forest on multi-variate features [temperature, rainfall, co2]
        features = region_df[["temperature", "rainfall", "co2"]].values
        iso_forest = IsolationForest(
            contamination=contamination,
            random_state=42,
            n_estimators=100
        )
        iso_preds = iso_forest.fit_predict(features)  # -1 represents an anomaly, 1 represents normal
        iso_scores = iso_forest.decision_function(features)

        region_df["is_iso_anomaly"] = (iso_preds == -1)
        region_df["iso_score"] = np.round(iso_scores, 4)

        # 2. Z-Score statistical analysis per metric
        for metric in ["temperature", "rainfall", "co2"]:
            mean_val = region_df[metric].mean()
            std_val = region_df[metric].std()
            z_scores = (region_df[metric] - mean_val) / (std_val if std_val > 0 else 1.0)
            region_df[f"{metric}_zscore"] = np.round(z_scores, 2)

        # Filter detected anomalies: Either Isolation Forest flagged it OR |z_score| >= 2.5
        for idx, row in region_df.iterrows():
            is_anomaly = False
            flagged_metric = "multi_variate"
            val = row["temperature"]
            severity = "MODERATE"
            score = abs(row["iso_score"])

            if abs(row["temperature_zscore"]) >= 2.5:
                is_anomaly = True
                flagged_metric = "temperature"
                val = row["temperature"]
                severity = "HIGH" if abs(row["temperature_zscore"]) >= 3.2 else "MODERATE"
                score = round(abs(row["temperature_zscore"]), 2)
            elif abs(row["rainfall_zscore"]) >= 2.8:
                is_anomaly = True
                flagged_metric = "rainfall"
                val = row["rainfall"]
                severity = "CRITICAL" if abs(row["rainfall_zscore"]) >= 3.5 else "HIGH"
                score = round(abs(row["rainfall_zscore"]), 2)
            elif abs(row["co2_zscore"]) >= 3.0:
                is_anomaly = True
                flagged_metric = "co2"
                val = row["co2"]
                severity = "HIGH"
                score = round(abs(row["co2_zscore"]), 2)
            elif row["is_iso_anomaly"]:
                is_anomaly = True
                flagged_metric = "climate_cluster"
                val = row["temperature"]
                severity = "MODERATE"

            if is_anomaly:
                anomaly_records.append({
                    "date": row["date"].strftime("%Y-%m-%d"),
                    "region": region,
                    "metric": flagged_metric,
                    "value": round(float(val), 2),
                    "score": float(score),
                    "severity": severity,
                    "algorithm": "IsolationForest+ZScore"
                })

    anomalies_df = pd.DataFrame(anomaly_records)
    # Sort by date descending
    anomalies_df = anomalies_df.sort_values(by="date", ascending=False)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    anomalies_df.to_csv(OUTPUT_FILE, index=False)

    print(f"[+] Anomaly detection complete:")
    print(f"    - Output File: {OUTPUT_FILE}")
    print(f"    - Total Climate Anomalies Detected: {len(anomalies_df):,}")
    return anomalies_df

if __name__ == "__main__":
    detect_climate_anomalies()

