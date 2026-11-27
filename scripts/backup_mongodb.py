# Universal MongoDB Backup Tool for EarthScape Climate Agency. Exports all database
# collections to portable JSON files inside earthscape-eproject/backup/json_dump/.
# Optionally runs mongodump if installed on the host. Ensur

import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from backend.db import get_db

BACKUP_DIR = ROOT_DIR / "backup"
JSON_DUMP_DIR = BACKUP_DIR / "json_dump"

def json_serial_fallback(obj):
    """JSON serializer for objects not serializable by default json code."""
    if isinstance(obj, datetime):
        return obj.isoformat()
    # ObjectId from pymongo/bson
    return str(obj)

def backup_database():
    print(" EarthScape Climate Agency - Database Backup Utility")

    JSON_DUMP_DIR.mkdir(parents=True, exist_ok=True)
    db = get_db()
    collections = db.list_collection_names()
    print(f"[*] Found {len(collections)} collections in database: {db.name}")

    total_docs = 0
    manifest = {
        "backup_timestamp": datetime.now(timezone.utc).isoformat(),
        "database": db.name,
        "collections": {}
    }

    for col_name in collections:
        col = db[col_name]
        docs = list(col.find({}))
        # Format filename
        out_file = JSON_DUMP_DIR / f"{col_name}.json"
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(docs, f, default=json_serial_fallback, indent=2)

        doc_count = len(docs)
        total_docs += doc_count
        manifest["collections"][col_name] = {
            "file": str(out_file.relative_to(ROOT_DIR)),
            "count": doc_count
        }
        print(f" [+] Exported '{col_name}': {doc_count:,} documents -> {out_file.name}")

    # Write backup manifest
    manifest_file = BACKUP_DIR / "backup_manifest.json"
    with open(manifest_file, "w", encoding="utf-8") as mf:
        json.dump(manifest, mf, indent=2)

    print(f"\n[+] Universal JSON Backup Completed:")
    print(f"    - Target Folder: {JSON_DUMP_DIR}")
    print(f"    - Total Documents Backed Up: {total_docs:,}")
    print(f"    - Manifest: {manifest_file.name}")

    # Optional check for mongodump CLI
    mongodump_path = shutil.which("mongodump")
    if mongodump_path:
        print("[*] Detected host mongodump tool. Creating native binary archive...")
        mongo_uri = os.getenv("MONGO_URI")
        archive_file = BACKUP_DIR / "earthscape_mongodump.archive"
        cmd = [mongodump_path, f"--uri={mongo_uri}", f"--archive={archive_file}", "--gzip"]
        try:
            subprocess.run(cmd, check=True)
            print(f" [+] Native mongodump archive created at: {archive_file}")
        except Exception as e:
            print(f" [!] Native mongodump notice: {e}")
    else:
        print("[*] (Note: Host mongodump utility not installed; JSON dump provides complete portability.)")


if __name__ == "__main__":
    backup_database()

