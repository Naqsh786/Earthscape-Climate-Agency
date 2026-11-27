# Real-Time Telemetry Stream Simulator for EarthScape Climate Agency.

import os
import random
import signal
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from backend.db import live_readings_col

REGIONS = ["Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan", "Gilgit-Baltistan"]
SOURCES = ["IoT-SensorNode-Alpha", "WeatherStation-Surface-01", "Satellite-EarthObs-3"]

BASE_TEMPS = {
    "Punjab": 25.0,
    "Sindh": 29.0,
    "Khyber Pakhtunkhwa": 18.0,
    "Balochistan": 22.0,
    "Gilgit-Baltistan": 10.0
}

running = True

def handle_sigint(signum, frame):
    global running
    print("\n[*] Stopping live feed generator cleanly (received Ctrl+C)...")
    running = False

def run_live_feed(interval=4.0, max_count=None):
    global running
    signal.signal(signal.SIGINT, handle_sigint)

    print(" EarthScape Climate Agency - Live Sensor Telemetry Stream")
    print(f"[*] Stream Interval: Every {interval} seconds")
    print(f"[*] Target Atlas Collection: 'live_readings' (Protected by 2-hr TTL index)")
    print("[*] Press Ctrl+C at any time to stop cleanly.\n")

    inserted_count = 0

    while running:
        region = random.choice(REGIONS)
        source = random.choice(SOURCES)
        now_dt = datetime.now(timezone.utc)
        now_str = now_dt.strftime("%Y-%m-%d %H:%M:%S")

        # Realistic readings with slight fluctuations
        temp = round(BASE_TEMPS[region] + random.uniform(-3.5, 3.5), 2)
        # Small chance of rain, higher in Punjab/Sindh
        rain = round(random.expovariate(1 / 4.0) if random.random() < 0.25 else 0.0, 2)
        co2 = round(418.0 + random.uniform(-2.0, 3.5), 2)

        # 2% chance of extreme reading for live alert testing
        if random.random() < 0.04:
            temp = round(temp + random.uniform(8.0, 14.0), 2)  # heat surge

        reading = {
            "date": now_dt.strftime("%Y-%m-%d"),
            "timestamp": now_dt,  # BSON Date object for TTL auto-expiration
            "time_str": now_str,
            "region": region,
            "temperature": temp,
            "rainfall": rain,
            "co2": co2,
            "source": source
        }

        try:
            live_readings_col().insert_one(reading)
            inserted_count += 1
            print(f"[{now_str}] Telemetry emitted: {region:<19} | Temp: {temp:>5.1f} deg C | Rain: {rain:>4.1f} mm | CO2: {co2:>5.1f} ppm | Source: {source}")
        except Exception as e:
            print(f"[!] Warning: Failed to insert live reading: {e}")

        if max_count and inserted_count >= max_count:
            break

        # Sleep interval seconds with interrupt handling
        sleep_elapsed = 0.0
        while sleep_elapsed < interval and running:
            time.sleep(0.5)
            sleep_elapsed += 0.5

    print(f"\n[+] Live feed ended. Total telemetry readings streamed to Atlas: {inserted_count}")

if __name__ == "__main__":
    count_arg = None
    if "--test" in sys.argv:
        count_arg = 3  # Test mode: insert 3 readings and exit cleanly
    run_live_feed(interval=3.5, max_count=count_arg)

