# Builds the final submission ZIP for Aptech eProject.
# The package is deliberately lean: application code, the single DOCX report, the demo
# video and the CSV data. Documentation sources, screenshots, dev-only helpers, tests for
# one-off checks, the database snapshot, local MongoDB and tool folders are all excluded.

import argparse
import fnmatch
import os
import re
import sys
import zipfile
from pathlib import Path

# CONFIGURATION

BATCH_GROUP_PREFIX = os.environ.get("EARTHSCAPE_BATCH_GROUP", "ADSE_7062").strip()

ROOT_DIR = Path(__file__).resolve().parent.parent

ZIP_NAME = f"{BATCH_GROUP_PREFIX}_BigData_EarthScape_Climate_Agency.zip"
ZIP_PATH = ROOT_DIR / ZIP_NAME

# Everything under these folders is shipped (minus the exclusions below).
INCLUDE_DIRS = [
    "backend",
    "frontend",
    "hadoop",
    "ml",
    "pipeline",
    "data",
]

# scripts/ is filtered to the files the project actually needs at run time.
SCRIPTS_ALLOWED = {
    "backup_mongodb.py",
    "restore_mongodb.py",
    "check_db.py",
    "live_feed.py",
    "run_pipeline.py",
    "run_pipeline.bat",
    "start_all.bat",
    "start_all.ps1",
    "start_local_mongodb.bat",
    "stop_all.bat",
}

INCLUDE_FILES = [
    "README.md",
    "requirements.txt",
    ".env.example",
    ".env",                     # shipped on purpose: evaluator needs working credentials
    "frontend/.env",
    "RUN_PROJECT.bat",
    "STOP_PROJECT.bat",
    "EarthScape_Climate_Agency_Documentation.docx",
    "EarthScape_Demo.mp4",
]

# The report and the recording live inside a Documentation folder, with the video
# in its own subfolder, so the submission opens on a clean structure.
ARCHIVE_PATHS = {
    "EarthScape_Climate_Agency_Documentation.docx":
        "Documentation/EarthScape_Climate_Agency_Documentation.docx",
    "EarthScape_Demo.mp4": "Documentation/Video/EarthScape_Demo.mp4",
}

EXCLUDE_PATTERNS = [
    "__pycache__/",
    "*.pyc",
    "*.pyo",
    ".pytest_cache/",
    ".coverage",
    "node_modules/",
    "frontend/dist/",
    "frontend/build/",
    "frontend/.vite/",
    ".git/",
    "*.zip",
    "*.tar.gz",
    "*.tar",
    "*.rar",
    ".vscode/",
    ".idea/",
    "*.swp",
    "*.swo",
    ".DS_Store",
    "Thumbs.db",
    "Desktop.ini",
    "*.log",
]

SECRET_PATTERNS = [
    (r"mongodb\+srv://[^:]+:[^@]+@", "MongoDB Atlas URI with credentials"),
    (r"JWT_SECRET\s*=\s*[^#\s]{20,}", "JWT_SECRET with real value"),
    (r"(?:api[_-]?key|secret[_-]?key|access[_-]?token)\s*[:=]\s*[A-Za-z0-9_\-]{32,}", "Possible API key/secret"),
    (r"(?i)(?:password|secret|key|token)\s*[:=]\s*[A-Za-z0-9_\-]{32,}", "Possible secret"),
]

PLACEHOLDER_PATTERNS = [
    r"your[_-]?atlas[_-]?uri",
    r"your[_-]?jwt[_-]?secret",
    r"your[_-]?secret[_-]?key",
    r"your[_-]?random[_-]?secret",
    r"your[_-]?jwt[_-]?token",
    r"<.*>",
    r"\[.*\]",
    r"changeme",
    r"replace[_-]?me",
    r"placeholder",
    r"example",
    r"dummy",
    r"test",
]


def should_exclude(rel_path: Path) -> bool:
    path_str = str(rel_path).replace("\\", "/")
    name = rel_path.name
    for pattern in EXCLUDE_PATTERNS:
        if pattern.endswith("/"):
            dir_pattern = pattern.rstrip("/")
            if dir_pattern in path_str.split("/"):
                return True
            if "/" in dir_pattern and (
                path_str == dir_pattern or path_str.startswith(dir_pattern + "/")
            ):
                return True
        elif pattern.startswith("*"):
            if fnmatch.fnmatch(name, pattern):
                return True
        elif fnmatch.fnmatch(name, pattern) or fnmatch.fnmatch(path_str, pattern):
            return True
    return False


def is_placeholder(text: str) -> bool:
    for pattern in PLACEHOLDER_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return True
    return bool(re.search(r"\*{3,}", text))


def scan_file_for_secrets(file_path: Path) -> list:
    # .env carries the working demo credentials by design (excluded from GitHub via .gitignore).
    if file_path.name in (".env.example", ".env"):
        return []
    try:
        content = file_path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return []
    findings = []
    for pattern, desc in SECRET_PATTERNS:
        for match in re.finditer(pattern, content):
            matched_text = match.group(0)
            if is_placeholder(matched_text):
                continue
            findings.append((desc, matched_text[:80]))
    return findings


def collect_files_to_zip() -> list:
    files = []
    for dir_name in INCLUDE_DIRS:
        dir_path = ROOT_DIR / dir_name
        if not dir_path.exists():
            print(f"[!] Warning: {dir_name} does not exist, skipping")
            continue
        for file_path in dir_path.rglob("*"):
            if not file_path.is_file():
                continue
            rel = file_path.relative_to(ROOT_DIR)
            if should_exclude(rel):
                continue
            files.append(rel)

    scripts_dir = ROOT_DIR / "scripts"
    for file_path in sorted(scripts_dir.iterdir()):
        if file_path.is_file() and file_path.name in SCRIPTS_ALLOWED:
            files.append(file_path.relative_to(ROOT_DIR))

    for file_name in INCLUDE_FILES:
        file_path = ROOT_DIR / file_name
        if file_path.exists() and file_path.is_file():
            rel = file_path.relative_to(ROOT_DIR)
            if rel not in files:
                files.append(rel)

    return sorted(files, key=str)


def parse_args():
    parser = argparse.ArgumentParser(description="Build the Aptech eProject submission ZIP.")
    parser.add_argument("--prefix", default=None, help="Batch prefix, e.g. ADSE_7062")
    return parser.parse_args()


def main():
    global BATCH_GROUP_PREFIX, ZIP_NAME, ZIP_PATH

    args = parse_args()
    if args.prefix:
        BATCH_GROUP_PREFIX = args.prefix.strip()
    BATCH_GROUP_PREFIX = BATCH_GROUP_PREFIX.rstrip("_")
    ZIP_NAME = f"{BATCH_GROUP_PREFIX}_BigData_EarthScape_Climate_Agency.zip"
    ZIP_PATH = ROOT_DIR / ZIP_NAME

    print(" EarthScape Climate Agency - Submission Packager")
    print(f" ZIP: {ZIP_NAME}")

    print("\n[1/4] Collecting files to package...")
    files = collect_files_to_zip()
    print(f"    Found {len(files)} files to include")

    print("\n[2/4] Scanning for secrets...")
    secret_results = {}
    for rel_path in files:
        findings = scan_file_for_secrets(ROOT_DIR / rel_path)
        if findings:
            secret_results[str(rel_path)] = findings
    if secret_results:
        print("\n[!!!] SECRET SCAN FAILED - Potential secrets found:")
        for file_path, findings in secret_results.items():
            print(f"\n  File: {file_path}")
            for desc, match in findings:
                print(f"    - {desc}: {match}")
        print("\n[!!!] ABORTING: Remove secrets before packaging.")
        sys.exit(1)
    print("    No secrets found. OK.")

    if (ROOT_DIR / ".env").exists():
        print("    NOTE: .env is included on purpose (evaluator credentials).")
        print("          .gitignore keeps it out of GitHub - never push the ZIP or .env to a public repo.")

    print("\n[3/4] Creating ZIP archive...")
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for rel_path in files:
            arcname = ARCHIVE_PATHS.get(rel_path.as_posix(), rel_path.as_posix())
            zf.write(ROOT_DIR / rel_path, arcname)
    print(f"    Created: {ZIP_PATH} ({ZIP_PATH.stat().st_size / 1024 / 1024:.2f} MB)")

    print("\n[4/4] Verifying ZIP contents...")
    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        names = zf.namelist()
        print(f"    Entries in ZIP: {len(names)}")
        top_level = sorted({name.split("/")[0] for name in names})
        print(f"    Top-level folders/files: {', '.join(top_level)}")
        for required in (
            ".env",
            "RUN_PROJECT.bat",
            "Documentation/EarthScape_Climate_Agency_Documentation.docx",
            "data/clean_data.csv",
        ):
            state = "OK" if required in names else "MISSING"
            print(f"    {state}: {required}")
        if "Documentation/Video/EarthScape_Demo.mp4" in names:
            print("    OK: Documentation/Video/EarthScape_Demo.mp4")
        else:
            print("    [!] EarthScape_Demo.mp4 is not in the package yet - add the video and rebuild.")

    print(f" SUCCESS: {ZIP_NAME} ready for submission")


if __name__ == "__main__":
    main()
