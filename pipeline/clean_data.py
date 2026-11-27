# Cleans raw climate records: 1. Imputes missing numerical values (temperature,
# rainfall, co2) using regional-monthly median baselines. 2. Clamps physically
# impossible sensor readings. 3. Produces data/clean_data.csv adher

import sys
from pathlib import Path
import pandas as pd
import numpy as np

ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_FILE = ROOT_DIR / "data" / "raw_climate.csv"
CLEAN_FILE = ROOT_DIR / "data" / "clean_data.csv"

def clean_climate_data(input_path=RAW_FILE, output_path=CLEAN_FILE):
    print(f"[*] Starting data cleaning process on: {input_path}")
    if not Path(input_path).exists():
        print(f"[!] Error: Raw data file {input_path} not found. Run data/generate_dataset.py first.")
        return None, 0, 0, 0

    df = pd.read_csv(input_path)
    initial_rows = len(df)
    print(f"    - Raw record count: {initial_rows:,}")

    # Parse and validate dates
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date", "region"])
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month

    # Track missing counts prior to imputation
    missing_temp = int(df["temperature"].isna().sum())
    missing_rain = int(df["rainfall"].isna().sum())
    missing_co2 = int(df["co2"].isna().sum())

    # Impute missing values using regional monthly median (preserves seasonal cycles)
    df["temperature"] = df.groupby(["region", "month"])["temperature"].transform(
        lambda grp: grp.fillna(grp.median())
    )
    df["rainfall"] = df.groupby(["region", "month"])["rainfall"].transform(
        lambda grp: grp.fillna(grp.median())
    )
    df["co2"] = df.groupby(["region", "year"])["co2"].transform(
        lambda grp: grp.fillna(grp.median())
    )

    # Secondary fallback for any remaining NaNs
    df["temperature"] = df["temperature"].fillna(df["temperature"].median()).round(2)
    df["rainfall"] = df["rainfall"].fillna(0.0).round(2)
    df["co2"] = df["co2"].fillna(415.0).round(2)

    # Clamp physically valid limits (WMO guidelines)
    df["temperature"] = df["temperature"].clip(lower=-40.0, upper=60.0)
    df["rainfall"] = df["rainfall"].clip(lower=0.0, upper=500.0)
    df["co2"] = df["co2"].clip(lower=300.0, upper=700.0)

    # Format date back to string YYYY-MM-DD
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")

    # Select standard data contract columns
    contract_cols = ["date", "region", "temperature", "rainfall", "co2"]
    clean_df = df[contract_cols].sort_values(by=["date", "region"])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    clean_df.to_csv(output_path, index=False)
    file_size_mb = output_path.stat().st_size / (1024 * 1024)

    print(f"[+] Data cleaning complete:")
    print(f"    - Output File: {output_path}")
    print(f"    - Clean Records: {len(clean_df):,}")
    print(f"    - Imputed Values: Temperature={missing_temp}, Rainfall={missing_rain}, CO2={missing_co2}")
    print(f"    - Final Cleaned Size: {file_size_mb:.2f} MB")
    return clean_df, missing_temp, missing_rain, missing_co2

if __name__ == "__main__":
    clean_climate_data()

