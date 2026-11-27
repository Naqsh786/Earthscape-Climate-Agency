# Machine Learning Module: Climate Trend Prediction using Linear Regression.

from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

ROOT_DIR = Path(__file__).resolve().parent.parent
CLEAN_FILE = ROOT_DIR / "data" / "clean_data.csv"
OUTPUT_FILE = ROOT_DIR / "data" / "predictions.csv"

def predict_climate_trends(clean_file=CLEAN_FILE, forecast_days=365):
    print(" EarthScape ML Engine - Linear Regression Trend Forecasting")

    if not clean_file.exists():
        raise FileNotFoundError(f"Cleaned dataset {clean_file} not found.")

    df = pd.read_csv(clean_file)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values(by=["region", "date"])

    max_date = df["date"].max()
    print(f"[*] Historical dataset spans up to: {max_date.strftime('%Y-%m-%d')}")
    print(f"[*] Generating {forecast_days}-day future forecast per region...")

    prediction_records = []
    regions = df["region"].unique()

    for region in regions:
        region_df = df[df["region"] == region].copy()
        
        # Feature: ordinal day index from start date
        base_time = region_df["date"].min()
        region_df["time_idx"] = (region_df["date"] - base_time).dt.days
        X = region_df[["time_idx"]].values

        # 1. Train Linear Regression for Temperature
        y_temp = region_df["temperature"].values
        temp_model = LinearRegression()
        temp_model.fit(X, y_temp)

        # 2. Train Linear Regression for Rainfall
        y_rain = region_df["rainfall"].values
        rain_model = LinearRegression()
        rain_model.fit(X, y_rain)

        # Future time steps
        last_idx = region_df["time_idx"].max()
        future_indices = np.arange(last_idx + 1, last_idx + forecast_days + 1).reshape(-1, 1)

        pred_temp = temp_model.predict(future_indices)
        pred_rain = np.clip(rain_model.predict(future_indices), 0, None)  # Rainfall cannot be negative

        # Add seasonal sinusoidal adjustment to future forecasts so temperature reflects winter/summer
        for i, f_idx in enumerate(range(last_idx + 1, last_idx + forecast_days + 1)):
            future_date = base_time + timedelta(days=int(f_idx))
            day_of_year = future_date.timetuple().tm_yday
            
            # Seasonal variation component
            seasonal_temp_offset = -12.0 * np.cos(2 * np.pi * (day_of_year - 20) / 365.25)
            adjusted_temp = round(float(pred_temp[i] + seasonal_temp_offset), 2)
            predicted_rain = round(float(pred_rain[i]), 2)

            prediction_records.append({
                "date": future_date.strftime("%Y-%m-%d"),
                "region": region,
                "metric": "temperature",
                "predicted_value": adjusted_temp,
                "model": "LinearRegression"
            })
            prediction_records.append({
                "date": future_date.strftime("%Y-%m-%d"),
                "region": region,
                "metric": "rainfall",
                "predicted_value": predicted_rain,
                "model": "LinearRegression"
            })

    pred_df = pd.DataFrame(prediction_records)
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    pred_df.to_csv(OUTPUT_FILE, index=False)

    print(f"[+] Trend forecasting complete:")
    print(f"    - Output File: {OUTPUT_FILE}")
    print(f"    - Total Forecast Predictions Generated: {len(pred_df):,}")
    return pred_df

if __name__ == "__main__":
    predict_climate_trends()

