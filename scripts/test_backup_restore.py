# Verifies database disaster recovery and JSON portability by: 1. Running
# scripts/backup_mongodb.py to export all collections. 2. Restoring data into a
# temporary test database ('earthscape_test_restore'). 3. Comparing docu

import sys
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env")

from backend.db import get_mongo_client, get_db
from scripts.backup_mongodb import backup_database
from scripts.restore_mongodb import restore_database

TEMP_DB_NAME = "earthscape_test_restore"


def main():
    print(" EARTHSCAPE - BACKUP & RESTORE INTEGRITY VERIFICATION TEST")

    # 1. Run full JSON backup
    print("\n--- Step 1: Exporting Production Backup ---")
    backup_database()

    # 2. Restore to temporary test database
    print("\n--- Step 2: Restoring to Temporary Database ---")
    restore_database(target_db_name=TEMP_DB_NAME)

    # 3. Verify Document Counts against Backup Snapshot
    print("\n--- Step 3: Comparing Exported Snapshot vs Restored Document Counts ---")
    client = get_mongo_client()
    test_db = client[TEMP_DB_NAME]

    import json
    manifest_file = PROJECT_ROOT / "backup" / "backup_manifest.json"
    with open(manifest_file, "r") as f:
        manifest = json.load(f)

    backed_up_cols = sorted(manifest["collections"].keys())
    all_match = True

    print(f"\n{'COLLECTION':<25} | {'EXPORTED SNAPSHOT':<18} | {'RESTORED COUNT':<16} | STATUS")

    for col in backed_up_cols:
        expected_count = manifest["collections"][col]["count"]
        actual_count = test_db[col].count_documents({})

        match = (expected_count == actual_count)
        if not match:
            all_match = False
        status_tag = "MATCH [OK]" if match else "MISMATCH [FAIL]"
        print(f"{col:<25} | {expected_count:<18} | {actual_count:<16} | {status_tag}")

    # 4. Clean up temporary test database
    print("\n--- Step 4: Purging Temporary Database to Protect 512 MB Quota ---")
    client.drop_database(TEMP_DB_NAME)
    print(f"[+] Dropped temporary database '{TEMP_DB_NAME}'. Quota preserved.")

    if all_match:
        print(" [OK] BACKUP & RESTORE INTEGRITY TEST: 100% PASS (All counts match)")
    else:
        print(" [!] BACKUP & RESTORE INTEGRITY TEST: FAILED (Count mismatch detected)")

    sys.exit(0 if all_match else 1)


if __name__ == "__main__":
    main()
