# Master Machine Learning Orchestrator for EarthScape Climate Agency.

import sys
import time
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from backend.db import (
    predictions_col,
    anomalies_col,
    correlations_col,
    job_logs_col,
)
from ml.forecast import predict_climate_trends
from ml.anomalies import detect_climate_anomalies
from ml.correlations import calculate_climate_correlations

def train_all_models():
    print(" EarthScape Climate Agency - Master ML Pipeline Training")

    start_dt = datetime.now(timezone.utc)
    start_time = time.time()

    # Step 1: Run Linear Regression Trend Forecasting
    print("\n[1/3] Training Trend Prediction Models (Linear Regression)...")
    pred_df = predict_climate_trends()

    # Step 2: Run Isolation Forest & Z-Score Anomaly Detection
    print("\n[2/3] Executing Anomaly Detection (Isolation Forest & Z-Score)...")
    anom_df = detect_climate_anomalies()

    # Step 3: Run Pearson Correlation Analysis
    print("\n[3/3] Calculating Correlation Matrices...")
    corr_df = calculate_climate_correlations()

    # Step 4: Load results into MongoDB Atlas collections
    print("\n[*] Synchronizing ML results with MongoDB Atlas...")

    # Load predictions
    predictions_col().delete_many({})  # Clear previous runs
    pred_records = pred_df.to_dict(orient="records")
    if pred_records:
        chunk_size = 2000
        for i in range(0, len(pred_records), chunk_size):
            predictions_col().insert_many(pred_records[i:i + chunk_size])
    print(f"    + Loaded {len(pred_records):,} predictions into 'predictions' collection.")

    # Load anomalies
    anomalies_col().delete_many({})
    anom_records = anom_df.to_dict(orient="records")
    if anom_records:
        anomalies_col().insert_many(anom_records)
    print(f"    + Loaded {len(anom_records):,} anomalies into 'anomalies' collection.")

    # Load correlations
    correlations_col().delete_many({})
    corr_records = corr_df.to_dict(orient="records")
    if corr_records:
        correlations_col().insert_many(corr_records)
    print(f"    + Loaded {len(corr_records):,} correlation records into 'correlations' collection.")

    # Step 5: Log performance to Atlas job_logs
    end_dt = datetime.now(timezone.utc)
    duration_sec = round(time.time() - start_time, 3)

    job_log = {
        "job_name": "Machine_Learning_Full_Training_Pipeline",
        "start_time": start_dt.isoformat(),
        "end_time": end_dt.isoformat(),
        "duration_seconds": duration_sec,
        "predictions_generated": len(pred_records),
        "anomalies_detected": len(anom_records),
        "correlation_pairs": len(corr_records),
        "target": "MongoDB_Atlas",
        "status": "SUCCESS"
    }
    job_logs_col().insert_one(job_log)

    # Read back confirmed counts from Atlas
    atlas_preds = predictions_col().count_documents({})
    atlas_anoms = anomalies_col().count_documents({})
    atlas_corrs = correlations_col().count_documents({})

    print("\n[+] Master ML Pipeline Completed Successfully!")
    print(f"    - Execution Time:         {duration_sec} seconds")
    print(f"    - Atlas 'predictions':    {atlas_preds:,} documents")
    print(f"    - Atlas 'anomalies':      {atlas_anoms:,} documents")
    print(f"    - Atlas 'correlations':   {atlas_corrs:,} documents")
    print(f"    - Performance logged to:  job_logs collection in Atlas")
    return job_log

if __name__ == "__main__":
    train_all_models()

