# Hadoop Streaming Mapper for EarthScape Climate Data. Reads lines from standard input
# (sys.stdin). Emits key-value pairs to standard output (sys.stdout): Format:
# <region>\t<year>-<month>\t<temperature>\t<rainfall>\t<co2>

import sys

def map_climate_records():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        parts = line.split(",")
        # Check header
        if parts[0].lower() in ["date", "timestamp"]:
            continue

        # Expected format: date, region, temperature, rainfall, co2
        if len(parts) >= 5:
            date_str = parts[0].strip()
            region = parts[1].strip()
            temp_str = parts[2].strip()
            rain_str = parts[3].strip()
            co2_str = parts[4].strip()

            # Extract year-month (e.g. "2024-07") from "2024-07-15"
            date_parts = date_str.split("-")
            if len(date_parts) >= 2:
                year_month = f"{date_parts[0]}-{date_parts[1]}"
            else:
                year_month = "UNKNOWN"

            try:
                temp = float(temp_str)
                rain = float(rain_str)
                co2 = float(co2_str)
                # Emit Tab-delimited: key \t value
                # Key: region#year_month
                # Value: temp,rain,co2,1
                print(f"{region}#{year_month}\t{temp:.2f},{rain:.2f},{co2:.2f},1")
            except ValueError:
                # Discard corrupted records during Map phase
                continue

if __name__ == "__main__":
    map_climate_records()

