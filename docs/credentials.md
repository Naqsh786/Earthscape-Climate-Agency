# EarthScape Climate Agency - Demo Credentials & Evaluator Access Guide

---

## 1. Demo Application Logins

These are the built-in demo accounts for the web application.

| Role | Username | Password | Email | Access |
|------|----------|----------|-------|--------|
| **Administrator** | `admin` | `Admin@123` | `admin@earthscape.org` | Full: Dashboard, ML Insights (retrain), Alerts (threshold editor, acknowledge), Admin Feedback (triage), Performance (job_logs) |
| **Analyst** | `analyst` | `Analyst@123` | `analyst@earthscape.org` | Read-only: Dashboard, ML Insights (view), Alerts (view), Feedback (submit) |

> **Note**: The demo credentials box on the login page appears only when `VITE_SHOW_DEMO_LOGIN=true` is set in `frontend/.env` (default: false).

---

## 2. Database Access (Evaluator)

### How the connection works (dual mode)

`backend/db.py` reads two keys from `.env` and picks one automatically at startup:

| Key | Role | Behaviour |
|-----|------|-----------|
| `MONGO_URI` | **Primary** | Pinned first with a 3-second ping. Normally your MongoDB Atlas `mongodb+srv://` string. |
| `MONGO_URI_FALLBACK` | **Fallback** | Used only if the primary ping fails — local MongoDB on `127.0.0.1:27017`. |

The startup log states which database is live, e.g. `[db] Connected using primary database (Atlas/TLS).` or `[db] Connected using fallback database (local MongoDB).` No credentials are printed. If both fail, the API returns the normal HTTP 503 `{"error": "Database service unavailable"}` instead of crashing.

> **The submission ZIP already contains a filled `.env`** (Atlas in `MONGO_URI`, local in `MONGO_URI_FALLBACK`), so the evaluator can run the project immediately. That `.env` is gitignored and is **not** published to GitHub — the repository keeps only `.env.example`.

### Option A: Use Your Own MongoDB Atlas (Recommended)
2. **Create a database user** with read/write permissions:
   - Username: `<YOUR_DB_USER>` (e.g., `eval_user`)
   - Password: `<YOUR_DB_PASSWORD>` (generate a strong password)
3. **Get the connection string** (Driver: Python 3.12+, SRV):
   ```
   mongodb+srv://<YOUR_DB_USER>:<YOUR_DB_PASSWORD>@<YOUR_CLUSTER>.mongodb.net/earthscape?tls=true
   ```
4. **Configure the project**:
   - Copy `.env.example` to `.env`
   - Set `MONGO_URI` to your connection string
   - Keep or edit `MONGO_URI_FALLBACK` (used automatically if Atlas is unreachable)
   - Set `JWT_SECRET_KEY` to a random 32+ character string
5. **Restore the database** from the included backup:
    ```powershell
    cd "<project folder>"
    .\.venv\Scripts\python scripts\restore_mongodb.py
    ```
   This loads all 11 collections (climate_readings, aggregates, anomalies, predictions, correlations, alerts, settings, users, feedback, live_readings, job_logs) from `backup/json_dump/`.
6. **Run the application**:
   ```powershell
   .\scripts\start_all.bat
   ```

### Option B: Use the Provided Atlas Cluster (Recommended for Evaluation)

If the evaluator has been given access to the project's Atlas cluster (it is written into the shipped `.env`):
1. Leave `MONGO_URI` in `.env` as supplied
2. Skip the restore step (data already exists in the cluster)
3. Run `.\scripts\start_all.bat` — the app connects to Atlas and logs `Connected using primary database`

If the evaluation machine cannot reach Atlas (firewall blocks port 27017), the app switches to the local fallback on its own; see §2b.

---

## 2b. Local MongoDB Mode (no internet required)

Some networks (campus Wi-Fi, mobile hotspot, restricted ISPs) block outbound port 27017, which makes Atlas unreachable no matter how the IP whitelist is configured. The project supports a real, local MongoDB server for exactly this case — no internet, no admin rights, no Docker.

1. Download the MongoDB Community **ZIP** build for Windows 7.0.x and extract it so this file exists:
   `.local-mongo\mongodb\bin\mongod.exe`
2. Start the server (or just run `scripts\start_all.bat`, which starts it automatically):
   ```powershell
   .\scripts\start_local_mongodb.bat
   ```
3. Leave `MONGO_URI_FALLBACK=mongodb://127.0.0.1:27017/earthscape` in `.env` — the app switches to it automatically when Atlas is unreachable. (Forcing local-only: point `MONGO_URI` at the same address.)
4. Load the data:
   ```powershell
   .\.venv\Scripts\python scripts\restore_mongodb.py
   ```
   Restores 13,457 documents across the 9 populated collections (the 2 live-telemetry/feedback collections start empty by design).
5. Run the app normally with `scripts\start_all.bat`.

Verified on 2026-11-17: 52/52 API tests and all 23 formal test cases pass against this local server, with the same code paths used for Atlas.

---

## 3. Verifying the Restore

After running `restore_mongodb.py`, verify the collections against the **`backup/backup_manifest.json`** file (generated during packaging). The manifest contains the exact document counts for each collection at the time of packaging.

> **Note**: The `live_readings` collection is TTL-managed (2-hour auto-expiry), so its document count changes continuously and will not match the manifest. Compare all other collections against the manifest counts.

Run verification:
```powershell
.\.venv\Scripts\python -c "
from backend.db import get_db
import json
db = get_db()
with open('backup/backup_manifest.json', 'r', encoding='utf-8') as f:
    manifest = json.load(f)
for col, info in manifest['collections'].items():
    actual = db[col].count_documents({})
    expected = info['count']
    status = 'OK' if actual == expected else 'MISMATCH'
    print(f'{col}: actual={actual}, expected={expected} [{status}]')
"
```

---

## 4. Security Notes

- **No secrets in the Git repository**: `.env` is gitignored (`.gitignore` → `.env`), so GitHub only ever sees `.env.example`. The **submission ZIP** deliberately includes a filled `.env` under the project root because Aptech requires working credentials in the deliverable; treat the ZIP as confidential and do not upload it to any public repository.
- **Passwords are hashed with scrypt** (Werkzeug 3.0 default). Plaintext passwords are never stored.
- **The backup in `backup/json_dump/` contains only data**, no credentials or connection strings.
- **The test database `earthscape_test` is ephemeral** — created and dropped automatically by `scripts/test_api.py`.
- **Only ONE submission is allowed per Aptech rules**. Ensure the ZIP contains everything before submitting.

---

## 5. Quick Start for Evaluator

The package ships no `.venv` and no `node_modules`; both are created automatically on first launch,
so the project stays portable between machines.

```powershell
# 1. Extract the ZIP and open the project folder
cd "<project folder>"

# 2. Double-click RUN_PROJECT.bat  (or run it here)
.\RUN_PROJECT.bat
#    First run: creates .venv, installs requirements.txt, runs npm install
#    Then: starts the Flask API, the React frontend and the live sensor feed

# 3. Open http://localhost:5173 and sign in with admin / Admin@123

# 4. Stop everything later
.\STOP_PROJECT.bat
```

The shipped `.env` already contains the working configuration, so no editing is needed. If the demo
cluster is empty on the evaluation machine, restore the bundled snapshot:

```powershell
.\.venv\Scripts\python.exe scripts\restore_mongodb.py
```

---

*All credentials above are for the demo application only. No production or personal credentials are stored in this project.*