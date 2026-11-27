# EarthScape Climate Agency - Complete End-to-End Data Pipeline Runner

import sys
import time
import os
from pathlib import Path
from datetime import datetime, timezone

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env")

try:
    from backend.db import job_logs_col
    HAVE_DB = True
except Exception:
    HAVE_DB = False


def log_pipeline_job(stage_name, duration_sec, status, details=None):
    """Logs pipeline stage duration and status into MongoDB Atlas job_logs."""
    if not HAVE_DB:
        return
    try:
        col = job_logs_col()
        col.insert_one({
            "job": stage_name,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "duration_seconds": round(duration_sec, 3),
            "status": status,
            "details": details or f"Stage completed with status {status}",
        })
    except Exception as e:
        print(f"    [!] Warning: Failed to log job to Atlas: {e}")


def run_stage(stage_number, name, script_func):
    """Executes a pipeline step, measures timing, and halts on failure."""
    print(f" [STAGE {stage_number}/7] {name.upper()}")

    t0 = time.perf_counter()
    try:
        result = script_func()
        duration = time.perf_counter() - t0
        print(f"\n[+] SUCCESS: Stage {stage_number} ({name}) completed in {duration:.2f}s")
        log_pipeline_job(f"Pipeline_Stage_{stage_number}_{name}", duration, "SUCCESS")
        return duration, result
    except Exception as exc:
        duration = time.perf_counter() - t0
        print(f"\n[-] FAILED: Stage {stage_number} ({name}) encountered an error after {duration:.2f}s:")
        print(f"    Error: {exc}")
        log_pipeline_job(f"Pipeline_Stage_{stage_number}_{name}", duration, "FAILED", str(exc))
        print("\n" + "!" * 70)
        print(f" [HALT] Pipeline terminated prematurely due to failure in stage: {name}")
        print("!" * 70)
        sys.exit(1)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="EarthScape Climate Agency - Full Data Pipeline Orchestrator", add_help=True)
    args = parser.parse_args()

    total_t0 = time.perf_counter()
    print(" EARTHSCAPE CLIMATE AGENCY - FULL DATA PIPELINE ORCHESTRATOR")
    print(f" Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Stage 1: Data Generation / Loading
    from data.generate_dataset import generate_climate_dataset
    d1, _ = run_stage(1, "Data Generation / Ingestion", generate_climate_dataset)

    # Stage 2: Data Cleaning (capture imputation counts)
    from pipeline.clean_data import clean_climate_data
    def _clean_wrapper():
        clean_df, missing_temp, missing_rain, missing_co2 = clean_climate_data()
        # Log with actual imputation counts
        log_pipeline_job(
            "Pipeline_Stage_2_Data_Cleaning_Imputation",
            0,  # duration logged by run_stage wrapper
            "SUCCESS",
            f"9,130 clean records, {missing_temp} temp + {missing_rain} rain + {missing_co2} CO2 values imputed"
        )
        return clean_df
    d2, _ = run_stage(2, "Data Cleaning & Imputation", _clean_wrapper)

    # Stage 3: HDFS Partitioning
    from hadoop.partition_hdfs import partition_data_for_hdfs
    d3, _ = run_stage(3, "HDFS Storage Partitioning", partition_data_for_hdfs)

    # Stage 4: Hadoop MapReduce Simulation
    from hadoop.run_mapreduce import run_hadoop_streaming_job
    d4, _ = run_stage(4, "Hadoop MapReduce Simulation", run_hadoop_streaming_job)

    # Stage 5: Database Seeding
    from backend.init_db import initialize_database
    d5, _ = run_stage(5, "MongoDB Atlas Seeding & Indexes", initialize_database)

    # Stage 6: Machine Learning Training
    from ml.train_models import train_all_models
    d6, _ = run_stage(6, "Machine Learning Model Training", train_all_models)

    # Stage 7: Dynamic Alert Engine
    from pipeline.alert_engine import evaluate_alerts
    d7, _ = run_stage(7, "Dynamic Alert Engine Evaluation", evaluate_alerts)

    total_duration = time.perf_counter() - total_t0

    # Summary Table
    print(" PIPELINE EXECUTION SUMMARY")
    print(f"  Stage 1: Data Generation/Ingestion : {d1:.2f}s")
    print(f"  Stage 2: Data Cleaning & Imputation: {d2:.2f}s")
    print(f"  Stage 3: HDFS Partitioning        : {d3:.2f}s")
    print(f"  Stage 4: Hadoop MapReduce         : {d4:.2f}s")
    print(f"  Stage 5: Atlas Seeding & Indexes   : {d5:.2f}s")
    print(f"  Stage 6: Machine Learning Training : {d6:.2f}s")
    print(f"  Stage 7: Dynamic Alert Engine      : {d7:.2f}s")
    print(f"  Total Pipeline Execution Time      : {total_duration:.2f}s")
    print(" [OK] Complete Big Data Pipeline executed successfully.")

    log_pipeline_job("Pipeline_Full_Run", total_duration, "SUCCESS", f"All 7 stages passed in {total_duration:.2f}s")


if __name__ == "__main__":
    main()
