# Comprehensive API & Security Test Suite for EarthScape Climate Agency.

import sys
import os
import json
import random
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Point at a throwaway database so the real one is never touched
os.environ["DB_NAME"] = "earthscape_test"

from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env")

from backend.app import create_app
from backend.db import get_mongo_client

app = create_app()
client = app.test_client()

PASS = "[PASS]"
FAIL = "[FAIL]"
results = []

TEST_DB_NAME = "earthscape_test"
BACKUP_DIR = PROJECT_ROOT / "backup" / "json_dump"


def check(label, response, expected_status, key_in_body=None, key_absent=None):
    """Assert status code and optional JSON keys."""
    ok = response.status_code == expected_status
    body = {}
    try:
        body = response.get_json() or {}
    except Exception:
        pass

    if ok and key_in_body:
        ok = key_in_body in body
    if ok and key_absent:
        ok = key_absent not in body

    icon = PASS if ok else FAIL
    results.append(ok)
    detail = f"HTTP {response.status_code}"
    if not ok:
        detail += f" | body={json.dumps(body)[:120]}"
    print(f"  {icon}  {label:<58} [{detail}]")
    return body


def seed_test_database():
    """Restore all collections from backup/json_dump into earthscape_test."""
    print(f"\n[*] Seeding test database '{TEST_DB_NAME}' from backup/json_dump...")
    if not BACKUP_DIR.exists():
        print(f"[!] Backup directory not found: {BACKUP_DIR}")
        print("    Run 'scripts/backup_mongodb.py' first.")
        sys.exit(1)

    client = get_mongo_client()
    test_db = client[TEST_DB_NAME]

    # Drop test database first to ensure clean state
    client.drop_database(TEST_DB_NAME)
    test_db = client[TEST_DB_NAME]

    json_files = list(BACKUP_DIR.glob("*.json"))
    if not json_files:
        print(f"[!] No JSON backup files found in {BACKUP_DIR}")
        sys.exit(1)

    total_restored = 0
    from bson import ObjectId

    for jf in json_files:
        col_name = jf.stem
        with open(jf, "r", encoding="utf-8") as f:
            docs = json.load(f)

        if not docs:
            print(f"    - {col_name}: empty, skipping")
            continue

        col = test_db[col_name]
        cleaned_docs = []
        for d in docs:
            d_copy = dict(d)
            if "_id" in d_copy and isinstance(d_copy["_id"], str) and len(d_copy["_id"]) == 24:
                try:
                    d_copy["_id"] = ObjectId(d_copy["_id"])
                except Exception:
                    pass
            cleaned_docs.append(d_copy)

        chunk_size = 5000
        for i in range(0, len(cleaned_docs), chunk_size):
            col.insert_many(cleaned_docs[i:i + chunk_size])

        total_restored += len(cleaned_docs)
        print(f"    - {col_name}: {len(cleaned_docs):,} documents")

    print(f"[+] Test database seeded: {total_restored:,} total documents restored.")
    return total_restored


def drop_test_database():
    """Drop the test database to leave zero trace."""
    print(f"\n[*] Dropping test database '{TEST_DB_NAME}'...")
    client = get_mongo_client()
    client.drop_database(TEST_DB_NAME)
    print(f"[+] Test database '{TEST_DB_NAME}' dropped. Production 'earthscape' untouched.")


# Seed test database before running tests
seed_test_database()

# 1. Health & Server Ping
print("\n=== 1. Health & System Status ===============================")
check("GET /api/health (Server online)", client.get("/api/health"), 200, key_in_body="status")


# 2. Authentication, RBAC & Credential Validation
print("\n=== 2. Auth, Password Hashing & RBAC Controls ===============")
suffix = random.randint(10000, 99999)
test_user = f"testanalyst{suffix}"
test_email = f"testanalyst{suffix}@example.com"
TEST_PASS = "TestPass123!"

# Normal signup (Analyst)
r = client.post("/api/auth/signup", json={
    "username": test_user,
    "email": test_email,
    "password": TEST_PASS
})
body = check("POST /api/auth/signup (Valid analyst registration)", r, 201, key_in_body="token")
analyst_token = body.get("token", "")
assert body.get("role") == "Analyst", "Public signup must ALWAYS enforce Analyst role"

# Duplicate signup conflict -> 409
r = client.post("/api/auth/signup", json={
    "username": test_user,
    "email": test_email,
    "password": TEST_PASS
})
check("POST /api/auth/signup (Duplicate username/email -> 409)", r, 409)

# Invalid inputs on signup
check("POST /api/auth/signup (Short password < 6 chars -> 422)", client.post("/api/auth/signup", json={
    "username": f"user{suffix}", "email": f"valid{suffix}@example.com", "password": "123"
}), 422)

check("POST /api/auth/signup (Invalid email syntax -> 422)", client.post("/api/auth/signup", json={
    "username": f"user{suffix}", "email": "not-an-email", "password": "ValidPassword123"
}), 422)

check("POST /api/auth/signup (Empty payload -> 422)", client.post("/api/auth/signup", json={}), 422)

# Successful Login
r = client.post("/api/auth/login", json={"username": test_user, "password": TEST_PASS})
check("POST /api/auth/login (Analyst login)", r, 200, key_in_body="token")
analyst_token = (r.get_json() or {}).get("token", analyst_token)

r = client.post("/api/auth/login", json={"username": "admin", "password": "Admin@123"})
body = check("POST /api/auth/login (Admin login)", r, 200, key_in_body="token")
admin_token = body.get("token", "")

# Login failure cases
check("POST /api/auth/login (Wrong password -> 401)", client.post("/api/auth/login", json={
    "username": "admin", "password": "WrongPassword999"
}), 401)

check("POST /api/auth/login (Non-existent user -> 401)", client.post("/api/auth/login", json={
    "username": "ghost_user_999", "password": "SomePassword123"
}), 401)

check("POST /api/auth/login (Empty credentials -> 422)", client.post("/api/auth/login", json={}), 422)

# /me Profile validation (ensure password_hash is NEVER leaked)
ah = {"Authorization": f"Bearer {analyst_token}"}
adh = {"Authorization": f"Bearer {admin_token}"}

check("GET /api/auth/me (Authenticated profile)", client.get("/api/auth/me", headers=ah), 200,
      key_in_body="username", key_absent="password_hash")
check("GET /api/auth/me (Missing token -> 401)", client.get("/api/auth/me"), 401)

# Tampered / Invalid JWT
tampered_token = analyst_token[:-4] + "ABCD"
check("GET /api/auth/me (Tampered JWT signature -> 401)", client.get("/api/auth/me", headers={
    "Authorization": f"Bearer {tampered_token}"
}), 401)

check("GET /api/auth/me (Malformed header format -> 401)", client.get("/api/auth/me", headers={
    "Authorization": "Basic 123456"
}), 401)

# Admin Creation Permissions
check("POST /api/auth/create-admin (Admin creates another admin -> 201)", client.post("/api/auth/create-admin", headers=adh, json={
    "username": f"admin2_{suffix}", "email": f"admin2_{suffix}@example.com", "password": "AdminPass456!"
}), 201)

check("POST /api/auth/create-admin (Analyst blocked from creating admin -> 403)", client.post("/api/auth/create-admin", headers=ah, json={
    "username": f"hacker_{suffix}", "email": f"hacker_{suffix}@example.com", "password": "HackerPass123!"
}), 403)


# 3. Climate Data, Aggregations & Pagination Limits
print("\n=== 3. Climate Telemetry, Aggregations & Pagination =========")
check("GET /api/climate/regions (List distinct provinces)", client.get("/api/climate/regions", headers=ah), 200, key_in_body="regions")

check("GET /api/climate/data (Paginated records: page=1, limit=10)", client.get("/api/climate/data?page=1&limit=10", headers=ah), 200, key_in_body="data")

check("GET /api/climate/data (Filter by region & year)", client.get("/api/climate/data?region=Punjab&year=2023&limit=5", headers=ah), 200, key_in_body="data")

# Pagination hard-cap test (spec: max 500 per page)
r = client.get("/api/climate/data?page=1&limit=9999", headers=ah)
body = check("GET /api/climate/data (Hard-cap limit=500 enforcement)", r, 200)
assert body.get("limit") <= 500, "API must clamp page limit to maximum 500 records"

# Non-integer / invalid year parameter
check("GET /api/climate/data (Invalid year string -> 422)", client.get("/api/climate/data?year=not_a_year", headers=ah), 422)

check("GET /api/climate/aggregates (Monthly aggregates for Punjab)", client.get("/api/climate/aggregates?region=Punjab", headers=ah), 200, key_in_body="aggregates")

check("GET /api/climate/live (Latest real-time sensor readings)", client.get("/api/climate/live", headers=ah), 200, key_in_body="live")

check("GET /api/climate/stats (MongoDB aggregation pipeline stats)", client.get("/api/climate/stats", headers=ah), 200, key_in_body="stats")

check("GET /api/climate/stats (Stats filtered by region)", client.get("/api/climate/stats?region=Sindh", headers=ah), 200, key_in_body="stats")


# 4. Machine Learning Forecasts & Model Governance
print("\n=== 4. Machine Learning Analytics & Admin Retrain Guard =====")
check("GET /api/ml/predictions (Regional predictions: Punjab)", client.get("/api/ml/predictions?region=Punjab", headers=ah), 200, key_in_body="predictions")

check("GET /api/ml/anomalies (Filter by severity=HIGH)", client.get("/api/ml/anomalies?severity=HIGH", headers=ah), 200, key_in_body="anomalies")

check("GET /api/ml/correlations (Pearson matrix pairs)", client.get("/api/ml/correlations", headers=ah), 200, key_in_body="correlations")

check("POST /api/ml/retrain (Analyst blocked from retrain -> 403)", client.post("/api/ml/retrain", headers=ah), 403)


# 5. Alerts & Dynamic Threshold Validation
print("\n=== 5. Alerts, Sensitivity & Dynamic Thresholds =============")
r = client.get("/api/alerts/", headers=ah)
body = check("GET /api/alerts/ (List active breach alerts)", r, 200, key_in_body="alerts")
alerts_list = body.get("alerts", [])

check("GET /api/alerts/settings (Fetch baseline thresholds)", client.get("/api/alerts/settings", headers=ah), 200, key_in_body="settings")

# Admin threshold update with alert count verification
check("PUT /api/alerts/settings (Admin updates temperature_max to 43)", client.put("/api/alerts/settings", headers=adh, json={
    "key": "temperature_max", "value": 43.0
}), 200)

# TC-09: Threshold sensitivity test - count should change
print("\n--- TC-09: Threshold Sensitivity Validation ---")
# Set threshold to 40 (lower) - should INCREASE alert count
r_40 = client.put("/api/alerts/settings", headers=adh, json={"key": "temperature_max", "value": 40.0})
body_40 = r_40.get_json() or {}
count_40 = body_40.get("alert_count", 0)

# Set threshold to 45 (higher) - should DECREASE alert count
r_45 = client.put("/api/alerts/settings", headers=adh, json={"key": "temperature_max", "value": 45.0})
body_45 = r_45.get_json() or {}
count_45 = body_45.get("alert_count", 0)

print(f"  Alert counts: temperature_max=40 -> {count_40}, =45 -> {count_45}")
assert count_40 > count_45, f"Expected count_40 ({count_40}) > count_45 ({count_45})"
print(f"  [PASS] Threshold sensitivity verified: count(40)={count_40} > count(45)={count_45}")

# Restore default threshold to 42.0 C
r_restore = client.put("/api/alerts/settings", headers=adh, json={"key": "temperature_max", "value": 42.0})
body_restore = r_restore.get_json() or {}
final_count = body_restore.get("alert_count", 0)
print(f"  Restored temperature_max=42 -> {final_count} alerts")

# Analyst blocked from threshold update
check("PUT /api/alerts/settings (Analyst blocked from threshold edit -> 403)", client.put("/api/alerts/settings", headers=ah, json={
    "key": "temperature_max", "value": 50.0
}), 403)

# Invalid threshold key / bad value types
check("PUT /api/alerts/settings (Invalid threshold key -> 422)", client.put("/api/alerts/settings", headers=adh, json={
    "key": "non_existent_key", "value": 40.0
}), 422)

check("PUT /api/alerts/settings (Non-numeric value -> 422)", client.put("/api/alerts/settings", headers=adh, json={
    "key": "temperature_max", "value": "forty_two"
}), 422)

# Restore default threshold to 42.0 C
client.put("/api/alerts/settings", headers=adh, json={"key": "temperature_max", "value": 42.0})

# Admin alert acknowledgement - get fresh alerts after threshold changes
r_alerts = client.get("/api/alerts/", headers=ah)
alerts_fresh = (r_alerts.get_json() or {}).get("alerts", [])
if alerts_fresh:
    first_id = alerts_fresh[0].get("_id")
    check("PUT /api/alerts/<id>/acknowledge (Admin acknowledges alert)", client.put(f"/api/alerts/{first_id}/acknowledge", headers=adh), 200)
    check("PUT /api/alerts/<id>/acknowledge (Analyst blocked -> 403)", client.put(f"/api/alerts/{first_id}/acknowledge", headers=ah), 403)
    check("PUT /api/alerts/<id>/acknowledge (Invalid ObjectId -> 422)", client.put("/api/alerts/invalid_id_format/acknowledge", headers=adh), 422)


# 6. User Feedback, Length Limits & Admin Triage Queue
print("\n=== 6. User Feedback System & Ticket Lifecycle ==============")
# Valid feedback submission
r = client.post("/api/feedback/", headers=ah, json={
    "category": "Data Discrepancy",
    "subject": "Automated verification test feedback",
    "message": "Testing feedback lifecycle transitions and input sanitation."
})
body = check("POST /api/feedback/ (Analyst submits feedback)", r, 201, key_in_body="id")
fb_id = body.get("id", "")

# Input length validation
check("POST /api/feedback/ (Subject exceeding 200 chars -> 422)", client.post("/api/feedback/", headers=ah, json={
    "category": "Bug Report",
    "subject": "X" * 205,
    "message": "Valid description"
}), 422)

check("POST /api/feedback/ (Message exceeding 2000 chars -> 422)", client.post("/api/feedback/", headers=ah, json={
    "category": "Bug Report",
    "subject": "Valid Subject",
    "message": "A" * 2050
}), 422)

check("POST /api/feedback/ (Empty subject/message -> 422)", client.post("/api/feedback/", headers=ah, json={
    "category": "Bug Report", "subject": "", "message": ""
}), 422)

# Admin feedback queue
check("GET /api/feedback/ (Admin views feedback triage queue)", client.get("/api/feedback/", headers=adh), 200, key_in_body="feedback")
check("GET /api/feedback/ (Analyst blocked from queue -> 403)", client.get("/api/feedback/", headers=ah), 403)

# Status transition tests
if fb_id:
    check("PUT /api/feedback/<id>/status (Update to IN_PROGRESS)", client.put(f"/api/feedback/{fb_id}/status", headers=adh, json={
        "status": "IN_PROGRESS"
    }), 200)

    check("PUT /api/feedback/<id>/status (Update to RESOLVED)", client.put(f"/api/feedback/{fb_id}/status", headers=adh, json={
        "status": "RESOLVED"
    }), 200)

    check("PUT /api/feedback/<id>/status (Invalid status string -> 422)", client.put(f"/api/feedback/{fb_id}/status", headers=adh, json={
        "status": "INVALID_STATE"
    }), 422)

    check("PUT /api/feedback/<id>/status (Analyst blocked -> 403)", client.put(f"/api/feedback/{fb_id}/status", headers=ah, json={
        "status": "RESOLVED"
    }), 403)


# 7. Performance & Audit Trail Logs
print("\n=== 7. Performance Audit Trail & Big Data Logs ==============")
check("GET /api/performance/logs (Admin fetches job execution logs)", client.get("/api/performance/logs?limit=5", headers=adh), 200, key_in_body="logs")
check("GET /api/performance/logs (Analyst blocked -> 403)", client.get("/api/performance/logs", headers=ah), 403)
check("GET /api/performance/logs (No token -> 401)", client.get("/api/performance/logs"), 401)


# Summary Report
passed = sum(results)
total  = len(results)
print(f"  EXTENDED API & SECURITY SUITE:  {passed}/{total} passed", end="")
if passed == total:
    print("  [OK] ALL PASSED (100%)")
else:
    print(f"  [WARN] {total - passed} FAILED - see failed items above")

# Clean up test database
drop_test_database()

sys.exit(0 if passed == total else 1)
