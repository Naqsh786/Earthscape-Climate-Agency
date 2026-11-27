# Database Initialization & Seeding Script for EarthScape Climate Agency. 1. Creates
# optimized indexes on all collections (including TTL auto-expiry index on
# live_readings). 2. Seeds default demo users (Admin and Analyst)

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
from werkzeug.security import generate_password_hash

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from backend.db import (
    get_db,
    users_col,
    climate_readings_col,
    live_readings_col,
    aggregates_col,
    alerts_col,
    settings_col,
    job_logs_col,
)

CONFIG_JSON = ROOT_DIR / "pipeline" / "config.json"
CLEAN_DATA_FILE = ROOT_DIR / "data" / "clean_data.csv"
AGGREGATES_FILE = ROOT_DIR / "data" / "aggregates.csv"

DEFAULT_SETTINGS = [
    {
        "key": "temperature_max",
        "value": 42.0,
        "unit": "C",
        "description": "Trigger alert when temperature exceeds this limit (Heatwave warning)"
    },
    {
        "key": "temperature_min",
        "value": -5.0,
        "unit": "C",
        "description": "Trigger alert when temperature drops below this limit (Severe frost warning)"
    },
    {
        "key": "rainfall_max",
        "value": 100.0,
        "unit": "mm",
        "description": "Trigger alert when daily rainfall exceeds this limit (Flash flood deluge warning)"
    },
    {
        "key": "co2_max",
        "value": 435.0,
        "unit": "ppm",
        "description": "Trigger alert when CO2 concentration exceeds critical environmental ceiling"
    }
]

DEMO_USERS = [
    {
        "username": "admin",
        "email": "admin@earthscape.org",
        "password_hash": generate_password_hash("Admin@123"),
        "role": "Admin",
        "full_name": "Chief Climate Administrator",
        "created_at": datetime.now(timezone.utc).isoformat()
    },
    {
        "username": "analyst",
        "email": "analyst@earthscape.org",
        "password_hash": generate_password_hash("Analyst@123"),
        "role": "Analyst",
        "full_name": "Senior Environmental Analyst",
        "created_at": datetime.now(timezone.utc).isoformat()
    }
]

def generate_offline_seed_json():
    """Generates portable JSON dump files in backup/json_dump for offline packaging."""
    json_dump_dir = ROOT_DIR / "backup" / "json_dump"
    json_dump_dir.mkdir(parents=True, exist_ok=True)

    # 1. users.json
    users_file = json_dump_dir / "users.json"
    with open(users_file, "w", encoding="utf-8") as f:
        json.dump(DEMO_USERS, f, default=str, indent=2)
    print(f"      + Exported demo users to: {users_file.name}")

    # 2. settings.json & config.json
    settings_file = json_dump_dir / "settings.json"
    config_dict = {s["key"]: s["value"] for s in DEFAULT_SETTINGS}
    with open(settings_file, "w", encoding="utf-8") as f:
        json.dump(DEFAULT_SETTINGS, f, default=str, indent=2)
    CONFIG_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_JSON, "w", encoding="utf-8") as f:
        json.dump(config_dict, f, indent=2)
    print(f"      + Exported settings to: {settings_file.name} & {CONFIG_JSON.name}")

    # 3. climate_readings.json
    if CLEAN_DATA_FILE.exists():
        df_clean = pd.read_csv(CLEAN_DATA_FILE)
        clean_file = json_dump_dir / "climate_readings.json"
        with open(clean_file, "w", encoding="utf-8") as f:
            json.dump(df_clean.to_dict(orient="records"), f, default=str, indent=2)
        print(f"      + Exported clean climate records ({len(df_clean):,} docs) to: {clean_file.name}")

    # 4. aggregates.json
    if AGGREGATES_FILE.exists():
        df_agg = pd.read_csv(AGGREGATES_FILE)
        agg_file = json_dump_dir / "aggregates.json"
        with open(agg_file, "w", encoding="utf-8") as f:
            json.dump(df_agg.to_dict(orient="records"), f, default=str, indent=2)
        print(f"      + Exported MapReduce aggregates ({len(df_agg):,} docs) to: {agg_file.name}")

    # 5. backup manifest
    manifest_file = ROOT_DIR / "backup" / "backup_manifest.json"
    manifest = {
        "backup_timestamp": datetime.now(timezone.utc).isoformat(),
        "database": "earthscape",
        "description": "Seed database backup for Aptech eProject evaluation",
        "collections": ["users", "settings", "climate_readings", "aggregates"]
    }
    with open(manifest_file, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"      + Generated backup manifest: {manifest_file.name}")

def initialize_database():
    print(" EarthScape Climate Agency - Database Initialization & Seeding")

    start_time = datetime.now(timezone.utc)
    mongo_uri = os.getenv("MONGO_URI", "")
    
    # Check if placeholder
    is_placeholder = not mongo_uri or "cluster0.abcde.mongodb.net" in mongo_uri
    if is_placeholder:
        print("[!] Notice: MONGO_URI is set to placeholder in .env.")
        print("    Generating offline seed JSON files into backup/json_dump/ ...")
        generate_offline_seed_json()
        print("\n[+] Offline seed datasets prepared in backup/json_dump/!")
        print("    Once you add your active MongoDB Atlas URI into .env, run:")
        print("    .\\.venv\\Scripts\\python backend\\init_db.py")
        return True

    try:
        db = get_db()
        # Test connection ping
        db.command('ping')
    except Exception as conn_err:
        print(f"[!] Warning: Could not connect to MongoDB ({conn_err}).")
        print("    Generating offline seed JSON files into backup/json_dump/ ...")
        generate_offline_seed_json()
        print("\n[+] Offline seed datasets prepared in backup/json_dump/!")
        print("    Once your MongoDB Atlas cluster or local MongoDB is reachable, run:")
        print("    .\\.venv\\Scripts\\python backend\\init_db.py")
        return False

    # Step 1: Create Indexes
    print("[1/5] Creating optimized MongoDB indexes...")
    users_col().create_index("username", unique=True)
    users_col().create_index("email", unique=True)
    
    climate_readings_col().create_index([("region", 1), ("date", 1)])
    aggregates_col().create_index([("region", 1), ("year_month", 1)])
    alerts_col().create_index([("status", 1), ("date", -1)])
    settings_col().create_index("key", unique=True)

    # Critical M0 Protection: TTL Index on live_readings (expire after 2 hours = 7200 seconds)
    live_readings_col().create_index("timestamp", expireAfterSeconds=7200)
    print("      - Created TTL index on live_readings (7200s auto-expiry for 512 MB M0 safety).")
    print("      - Created compound indexes on (region, date) and (region, year_month).")

    # Step 2: Seed Demo Users
    print("[2/5] Seeding demo users with hashed credentials...")
    users_created = 0
    for u in DEMO_USERS:
        existing = users_col().find_one({"username": u["username"]})
        if not existing:
            users_col().insert_one(u)
            users_created += 1
            print(f"      + Created user: {u['username']} (Role: {u['role']})")
        else:
            print(f"      * User already exists: {u['username']} (Role: {existing.get('role')})")

    # Step 3: Seed Settings & Export config.json
    print("[3/5] Seeding alert threshold settings & syncing config.json...")
    config_dict = {}
    for s in DEFAULT_SETTINGS:
        settings_col().update_one({"key": s["key"]}, {"$set": s}, upsert=True)
        config_dict[s["key"]] = s["value"]

    CONFIG_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_JSON, "w", encoding="utf-8") as f:
        json.dump(config_dict, f, indent=4)
    print(f"      - Alert thresholds saved to database and exported to: {CONFIG_JSON}")

    # Step 4: Load Clean Historical Data (if available)
    records_loaded = 0
    if CLEAN_DATA_FILE.exists():
        print(f"[4/5] Loading clean historical climate records from {CLEAN_DATA_FILE}...")
        df_clean = pd.read_csv(CLEAN_DATA_FILE)
        # Check if already populated to avoid duplicate insertion
        existing_count = climate_readings_col().count_documents({})
        if existing_count == 0:
            records = df_clean.to_dict(orient="records")
            # Insert in chunks of 5000
            chunk_size = 5000
            for i in range(0, len(records), chunk_size):
                climate_readings_col().insert_many(records[i:i + chunk_size])
            records_loaded = len(records)
            print(f"      + Successfully loaded {records_loaded:,} climate records.")
        else:
            print(f"      * Collection already contains {existing_count:,} records. Skipping re-insertion.")
    else:
        print("[4/5] Note: data/clean_data.csv not found yet. Historical records will be loaded once generated.")

    # Step 5: Load MapReduce Aggregates (if available)
    agg_loaded = 0
    if AGGREGATES_FILE.exists():
        print(f"[5/5] Loading MapReduce aggregates from {AGGREGATES_FILE}...")
        df_agg = pd.read_csv(AGGREGATES_FILE)
        existing_agg = aggregates_col().count_documents({})
        if existing_agg == 0:
            agg_records = df_agg.to_dict(orient="records")
            aggregates_col().insert_many(agg_records)
            agg_loaded = len(agg_records)
            print(f"      + Successfully loaded {agg_loaded:,} aggregate records.")
        else:
            print(f"      * Aggregates collection already contains {existing_agg:,} records.")
    else:
        print("[5/5] Note: data/aggregates.csv not found yet. Aggregates will be loaded after running MapReduce.")

    # Step 6: Verify and read back counts directly from Atlas
    print("[5/5] Confirming document counts by reading back from Atlas...")
    actual_climate = climate_readings_col().count_documents({})
    actual_aggregates = aggregates_col().count_documents({})
    actual_users = users_col().count_documents({})
    actual_settings = settings_col().count_documents({})

    # Also keep offline backup updated as portable fallback
    generate_offline_seed_json()

    # Record initialization log in Atlas job_logs
    end_time = datetime.now(timezone.utc)
    duration = round((end_time - start_time).total_seconds(), 3)
    job_logs_col().insert_one({
        "job_name": "Database_Initialization_And_Seeding",
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat(),
        "duration_seconds": duration,
        "users_count": actual_users,
        "climate_readings_count": actual_climate,
        "aggregates_count": actual_aggregates,
        "settings_count": actual_settings,
        "target": "MongoDB_Atlas",
        "status": "SUCCESS"
    })

    print(f"\n[+] MongoDB Atlas was updated successfully!")
    print(f"    - climate_readings in Atlas: {actual_climate:,} documents")
    print(f"    - aggregates in Atlas:       {actual_aggregates:,} documents")
    print(f"    - users in Atlas:            {actual_users:,} documents")
    print(f"    - settings in Atlas:         {actual_settings:,} documents")
    print(f"    - Total Execution Time:      {duration} seconds")
    print("    - Offline JSON fallback:     Preserved in backup/json_dump/")
    return True

if __name__ == "__main__":
    initialize_database()

