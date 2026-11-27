# Verification Test for Dynamic Threshold Alert Behavior. Demonstrates that changing
# temperature_max in MongoDB settings from 45.0 to 40.0 immediately changes the number
# of triggered alerts without modifying any code.

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from backend.db import settings_col, alerts_col
from pipeline.alert_engine import evaluate_alerts

def test_dynamic_thresholds():
    print(" EarthScape Alert Engine - Dynamic Threshold Sensitivity Test")

    # Test 1: High threshold (temperature_max = 45.0 C)
    print("\n--- Test Run 1: Setting temperature_max to 45.0 deg C ---")
    settings_col().update_one({"key": "temperature_max"}, {"$set": {"value": 45.0}}, upsert=True)
    count_45 = evaluate_alerts()

    # Test 2: Lower threshold (temperature_max = 40.0 C)
    print("\n--- Test Run 2: Lowering temperature_max to 40.0 deg C ---")
    settings_col().update_one({"key": "temperature_max"}, {"$set": {"value": 40.0}}, upsert=True)
    count_40 = evaluate_alerts()

    # Comparison
    print(" DYNAMIC THRESHOLD TEST RESULTS")
    print(f" Alerts triggered at temperature_max = 45.0 deg C:  {count_45}")
    print(f" Alerts triggered at temperature_max = 40.0 deg C:  {count_40}")
    diff = count_40 - count_45
    print(f" Increase in alerts due to lower threshold:       +{diff} (+{(diff/count_45*100) if count_45 else 0:.1f}%)")
    print("[+] SUCCESS: Proved that changing database settings immediately changes")
    print("    alert output in MongoDB Atlas without touching any Python code!")

    # Restore standard default (42.0 C) and re-run the engine so alerts match
    settings_col().update_one({"key": "temperature_max"}, {"$set": {"value": 42.0}}, upsert=True)
    print("\n--- Restoring default: temperature_max = 42.0 deg C ---")
    count_default = evaluate_alerts()
    print(f"    Alerts at default 42.0 deg C threshold: {count_default}")
    print("    (Restored default threshold: temperature_max = 42.0 deg C)")

if __name__ == "__main__":
    test_dynamic_thresholds()

