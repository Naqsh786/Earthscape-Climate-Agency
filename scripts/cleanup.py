# Purges Python bytecode (__pycache__), temporary files, and local build caches to keep
# disk usage strictly contained inside D: drive without leaking into C:.

import os
import shutil
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

def cleanup():
    print(f"[*] Starting cleanup in: {ROOT_DIR}")
    deleted_dirs = 0
    deleted_files = 0

    # 1. Purge __pycache__ and .pyc files
    for root, dirs, files in os.walk(ROOT_DIR):
        for d in list(dirs):
            if d in ["__pycache__", ".pytest_cache"]:
                target = Path(root) / d
                try:
                    shutil.rmtree(target, ignore_errors=True)
                    print(f" [-] Deleted folder: {target.relative_to(ROOT_DIR)}")
                    deleted_dirs += 1
                except Exception as e:
                    pass
        for f in files:
            if f.endswith((".pyc", ".pyo", ".log")):
                target = Path(root) / f
                try:
                    target.unlink()
                    deleted_files += 1
                except Exception:
                    pass

    print(f"[+] Cleanup completed: {deleted_dirs} cache directories, {deleted_files} temp files removed.")

if __name__ == "__main__":
    cleanup()

