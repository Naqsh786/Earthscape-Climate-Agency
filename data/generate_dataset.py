# Generates a realistic multi-region climate dataset adhering to WMO scientific
# standards. Includes seasonal weather cycles, regional climate baselines, and
# deliberate missing values/outliers to thoroughly exercise data cl

import os
import sys
import random
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
OUTPUT_FILE = DATA_DIR / "raw_climate.csv"

# Regional climate profiles: (base_temp, temp_amplitude, base_rain, rain_peak_month, base_co2)
REGION_PROFILES = {
    "Punjab": {
        "base_temp": 24.5, "temp_amp": 14.0, "base_rain": 35.0, "rain_peak": 7, "co2_base": 418.0
    },
    "Sindh": {
        "base_temp": 28.0, "temp_amp": 12.0, "base_rain": 18.0, "rain_peak": 8, "co2_base": 422.0
    },
    "Khyber Pakhtunkhwa": {
        "base_temp": 18.0, "temp_amp": 13.0, "base_rain": 55.0, "rain_peak": 8, "co2_base": 412.0
    },
    "Balochistan": {
        "base_temp": 21.0, "temp_amp": 15.0, "base_rain": 12.0, "rain_peak": 2, "co2_base": 410.0
    },
    "Gilgit-Baltistan": {
        "base_temp": 9.5, "temp_amp": 16.0, "base_rain": 25.0, "rain_peak": 5, "co2_base": 405.0
    }
}

DATA_SOURCES = ["WeatherStation-Surface", "Satellite-EarthObs", "IoT-SensorNode"]

def generate_climate_dataset(start_date="2021-01-01", end_date="2025-12-31", random_seed=42, force=False):
    # Check if a real dataset already exists in data/
    if OUTPUT_FILE.exists() and not force and os.environ.get("REGENERATE_DATA", "").lower() != "true":
        file_size_mb = OUTPUT_FILE.stat().st_size / (1024 * 1024)
        print(f"[*] Found existing dataset at: {OUTPUT_FILE} ({file_size_mb:.2f} MB)")
        print("    Using existing dataset (skipping synthetic generation).")
        print("    (Note: If this is your own real climate CSV, it will be cleaned directly by pipeline/clean_data.py)")
        return OUTPUT_FILE

    random.seed(random_seed)
    np.random.seed(random_seed)

    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")
    delta_days = (end - start).days + 1

    records = []
    print(f"[*] Generating synthetic climate dataset from {start_date} to {end_date}...")

    for day_idx in range(delta_days):
        current_date = start + timedelta(days=day_idx)
        day_of_year = current_date.timetuple().tm_yday
        month = current_date.month
        year = current_date.year

        for region, profile in REGION_PROFILES.items():
            # 1. Temperature: seasonal sinusoidal wave + annual global warming trend (0.05 C / yr) + noise
            year_trend = (year - 2021) * 0.06
            season_factor = -np.cos(2 * np.pi * (day_of_year - 20) / 365.25)
            temperature = (
                profile["base_temp"] 
                + profile["temp_amp"] * season_factor 
                + year_trend 
                + np.random.normal(0, 1.8)
            )

            # 2. Rainfall: monsoon/seasonal probability + exponential distribution + noise
            is_monsoon = (month in [7, 8]) and (region in ["Punjab", "Sindh", "Khyber Pakhtunkhwa"])
            is_winter_rain = (month in [1, 2]) and (region == "Balochistan")
            rain_prob = 0.40 if (is_monsoon or is_winter_rain) else 0.12
            if random.random() < rain_prob:
                rain_scale = profile["base_rain"] * (2.5 if is_monsoon else 1.2)
                rainfall = max(0.0, np.random.exponential(scale=rain_scale / 10.0))
            else:
                rainfall = 0.0

            # 3. CO2: steadily rising baseline (+2.2 ppm/year) + seasonal plant uptake cycle + noise
            co2 = (
                profile["co2_base"] 
                + (year - 2021) * 2.3 
                + 3.5 * np.sin(2 * np.pi * day_of_year / 365.25)
                + np.random.normal(0, 0.8)
            )

            source = random.choice(DATA_SOURCES)

            # 4. Inject intentional outliers & corruptions for data cleaning and anomaly detection:
            # - Random missing temperature or rainfall (approx 1.5% probability)
            if random.random() < 0.015:
                temperature = None
            elif random.random() < 0.012:
                rainfall = None
            elif random.random() < 0.008:
                co2 = None

            # - Severe extreme heatwave or rainstorm spike (0.5% probability)
            if temperature is not None and random.random() < 0.005:
                temperature += random.uniform(8.0, 15.0)  # heatwave spike
            if rainfall is not None and random.random() < 0.005:
                rainfall += random.uniform(80.0, 160.0)   # extreme flash flood deluge

            records.append({
                "date": current_date.strftime("%Y-%m-%d"),
                "year": year,
                "month": month,
                "region": region,
                "temperature": round(temperature, 2) if temperature is not None else None,
                "rainfall": round(rainfall, 2) if rainfall is not None else None,
                "co2": round(co2, 2) if co2 is not None else None,
                "source": source
            })

    df = pd.DataFrame(records)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_FILE, index=False)
    file_size_mb = OUTPUT_FILE.stat().st_size / (1024 * 1024)

    print(f"[+] Dataset successfully created: {OUTPUT_FILE}")
    print(f"    - Total Records: {len(df):,}")
    print(f"    - Missing Values: Temp={df['temperature'].isna().sum()}, Rain={df['rainfall'].isna().sum()}, CO2={df['co2'].isna().sum()}")
    print(f"    - File Size: {file_size_mb:.2f} MB (Well within 300 MB Aptech limit)")
    return OUTPUT_FILE

if __name__ == "__main__":
    force_gen = "--force" in sys.argv
    generate_climate_dataset(force=force_gen)

