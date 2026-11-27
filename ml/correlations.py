# Statistical Analysis Module: Pearson Correlation between Climate Variables.

from pathlib import Path
import numpy as np
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
CLEAN_FILE = ROOT_DIR / "data" / "clean_data.csv"
OUTPUT_FILE = ROOT_DIR / "data" / "correlation.csv"

def calculate_climate_correlations(clean_file=CLEAN_FILE):
    print(" EarthScape ML Engine - Pearson Climate Correlation Matrix")

    if not clean_file.exists():
        raise FileNotFoundError(f"Cleaned dataset {clean_file} not found.")

    df = pd.read_csv(clean_file)
    metrics = ["temperature", "rainfall", "co2"]

    # Calculate overall Pearson correlation matrix
    corr_matrix = df[metrics].corr(method="pearson").round(4)
    print("[*] Global Pearson Correlation Matrix:")
    print(corr_matrix)

    correlation_records = []
    pairs = [
        ("co2", "temperature", "Positive greenhouse effect: rising CO2 accelerates atmospheric warming"),
        ("temperature", "rainfall", "Evaporation & precipitation dynamics during summer heat cycles"),
        ("co2", "rainfall", "Indirect feedback loop between greenhouse gas concentration and heavy storm deluges")
    ]

    for m_a, m_b, interpretation in pairs:
        coef = float(corr_matrix.loc[m_a, m_b])
        # Determine strength
        strength = "Strong" if abs(coef) >= 0.7 else ("Moderate" if abs(coef) >= 0.4 else "Weak")
        direction = "Positive" if coef > 0 else "Negative"

        correlation_records.append({
            "metric_a": m_a,
            "metric_b": m_b,
            "coefficient": coef,
            "strength": f"{strength} {direction}",
            "interpretation": interpretation
        })

    # Also compute per-region correlations for deeper regional insights
    for region in df["region"].unique():
        r_df = df[df["region"] == region]
        r_corr = r_df[metrics].corr(method="pearson")
        co2_temp_coef = round(float(r_corr.loc["co2", "temperature"]), 4)
        correlation_records.append({
            "metric_a": f"co2 ({region})",
            "metric_b": f"temperature ({region})",
            "coefficient": co2_temp_coef,
            "strength": "Positive" if co2_temp_coef > 0 else "Negative",
            "interpretation": f"Regional correlation in {region}"
        })

    corr_df = pd.DataFrame(correlation_records)
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    corr_df.to_csv(OUTPUT_FILE, index=False)

    print(f"\n[+] Correlation matrix successfully generated:")
    print(f"    - Output File: {OUTPUT_FILE}")
    print(f"    - Total Correlation Pairs Computed: {len(corr_df)}")
    return corr_df

if __name__ == "__main__":
    calculate_climate_correlations()

