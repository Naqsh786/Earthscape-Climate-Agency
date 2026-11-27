# Universal MongoDB Restore Tool for EarthScape Climate Agency. Restores all database
# collections from earthscape-eproject/backup/json_dump/*.json into any MongoDB target
# (Atlas or local instance specified by MONGO_URI).

import json
import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from backend.db import get_db

BACKUP_DIR = ROOT_DIR / "backup"
JSON_DUMP_DIR = BACKUP_DIR / "json_dump"

def restore_database(target_db_name=None):
    print(" EarthScape Climate Agency - Database Restore Utility")

    if not JSON_DUMP_DIR.exists():
        print(f"[X] Error: Backup folder {JSON_DUMP_DIR} not found. Run scripts/backup_mongodb.py first.")
        return

    json_files = list(JSON_DUMP_DIR.glob("*.json"))
    if not json_files:
        print(f"[X] No JSON backup files found in {JSON_DUMP_DIR}.")
        return

    from backend.db import get_mongo_client
    client = get_mongo_client()
    db_name = target_db_name or os.getenv("DB_NAME", "earthscape")
    db = client[db_name]
    print(f"[*] Restoring into target database: {db.name}")

    total_restored = 0
    for jf in json_files:
        col_name = jf.stem
        with open(jf, "r", encoding="utf-8") as f:
            docs = json.load(f)

        if not docs:
            print(f" [*] '{col_name}' is empty in backup. Skipping.")
            continue

        col = db[col_name]
        # Remove _id if it's a string representation to let mongo re-index or preserve
        cleaned_docs = []
        for d in docs:
            d_copy = dict(d)
            if "_id" in d_copy and isinstance(d_copy["_id"], str) and len(d_copy["_id"]) == 24:
                from bson import ObjectId
                try:
                    d_copy["_id"] = ObjectId(d_copy["_id"])
                except Exception:
                    pass
            cleaned_docs.append(d_copy)

        # Bulk upsert or insert
        col.delete_many({})  # Clear previous data in collection before restore
        chunk_size = 5000
        for i in range(0, len(cleaned_docs), chunk_size):
            col.insert_many(cleaned_docs[i:i + chunk_size])

        total_restored += len(cleaned_docs)
        print(f" [+] Restored '{col_name}': {len(cleaned_docs):,} documents from {jf.name}")

    print(f"\n[+] Universal Database Restore Complete: {total_restored:,} total documents restored.")

if __name__ == "__main__":
    restore_database()

