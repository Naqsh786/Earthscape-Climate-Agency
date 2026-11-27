# EarthScape Climate Agency — Developer Guide

**Version**: 1.0 (2026-11-14)
**Audience**: Developers extending or maintaining the platform

---

## 1. Architecture Overview

### 1.1 Module Map

```
earthscape-eproject/
├── backend/              # Flask REST API (JWT, RBAC, 7 route modules)
│   ├── app.py           # Flask factory, CORS, error handlers
│   ├── db.py            # MongoDB connection (TLS/certifi), collection helpers
│   ├── init_db.py       # Idempotent Atlas seeding, indexes, TTL, demo users
│   ├── routes/
│   │   ├── auth.py      # Signup, login, /me, create-admin (scrypt, JWT)
│   │   ├── climate.py   # Regions, paginated data, aggregates, live, stats
│   │   ├── ml.py        # Predictions, anomalies, correlations, retrain (Admin)
│   │   ├── alerts.py    # List, acknowledge, settings CRUD (dynamic thresholds)
│   │   ├── feedback.py  # Submit, admin list, status transitions
│   │   └── performance.py # Job_logs audit trail (Admin)
│   └── utils.py         # RBAC decorators, pagination, serialization
├── pipeline/     # Data imputation + dynamic alert engine
│   ├── clean_data.py    # Regional-monthly median imputation (Temp=144, Rain=97, CO2=75)
│   ├── alert_engine.py  # Threshold evaluation from settings; 4 rules; 149 alerts @ 42°C
│   └── config.json      # Fallback thresholds (if Atlas unavailable)
├── data/                # CSV datasets (raw, clean, aggregates, alerts, correlations)
├── frontend/            # React 19 + Vite dashboard
│   ├── src/
│   │   ├── components/  # Reusable UI (Navbar, ProtectedRoute, Spinner)
│   │   ├── context/     # AuthContext (JWT, Axios interceptor, 401 redirect)
│   │   ├── pages/       # Dashboard, MLInsights, Alerts, Feedback, AdminFeedback, Performance
│   │   ├── api/         # axios.js (base URL, auth header, 401 redirect)
│   │   ├── App.jsx      # Routes, lazy loading, Suspense boundaries
│   │   └── main.jsx     # Entry point
│   ├── index.html       # Vite entry HTML
│   ├── vite.config.js   # Proxy /api → localhost:5000, React plugin
│   └── package.json     # React 19, Recharts, Leaflet, React Router
├── hadoop/              # Hadoop Streaming simulation
│   ├── mapper.py        # stdin → region-month\tmetric (temp avg/min/max, rain sum, co2 avg)
│   ├── reducer.py       # Aggregates per key → monthly summaries
│   ├── run_mapreduce.py # Orchestrates mapper | sort | reducer; 300 rows in 0.12s
│   ├── partition_hdfs.py # 25 partitions: year=YYYY/region=REGION/data.csv
│   └── hdfs_storage/    # Partitioned CSV files (gitignored)
├── ml/                  # Machine Learning pipeline
│   ├── forecast.py      # Linear Regression 365-day forecast (3,650 preds)
│   ├── anomalies.py     # Isolation Forest (0.02) + Z-score (|z|≥2.5) → 189 anomalies
│   ├── correlations.py # Pearson r (8 pairs, global r≈+0.3134)
│   └── train_models.py      # Syncs all ML outputs to Atlas collections
├── scripts/             # Automation & operations
│   ├── run_pipeline.py      # 7-stage orchestrator (~26s), logs to job_logs
│   ├── test_api.py          # 52 checks against earthscape_test (seeded from backup)
│   ├── test_backup_restore.py # Backup → restore to temp DB → compare counts → drop
│   ├── backup_mongodb.py    # JSON export of all 11 collections → backup/json_dump/
│   ├── restore_mongodb.py   # JSON import to any target DB
│   ├── live_feed.py     # 3.5s sensor telemetry with heat surges + TTL
│   ├── start_all.bat / .ps1 # One-click launcher (Flask + React + live feed)
│   ├── stop_all.bat     # Stops the API, frontend, live feed and local MongoDB
│   └── cleanup_test_data.py # One-off: remove test users/feedback from production
├── backup/              # Portable JSON disaster recovery
│   ├── json_dump/       # 11 *.json files (gitignored)
│   └── backup_manifest.json # Timestamp, DB name, collection counts
└── docs/                # All documentation (this file, schemas, guides, etc.)
```

### 1.2 Data Flow Summary

```
Synthetic Generator → Clean/Impute → HDFS Partition → MapReduce (300 agg)
                                                      ↓
                    Live Feed (3.5s, TTL 2hr) → MongoDB Atlas (11 collections)
                                                      ↓
                    ML Pipeline (LinearReg, IsoForest, Pearson) → Atlas
                                                      ↓
                    Alert Engine (dynamic thresholds) → Atlas
                                                      ↓
                    Flask API (JWT, RBAC) ←→ React Dashboard (Recharts, Leaflet)
```

---

## 2. Local Setup

### 2.1 Prerequisites
- Windows 10/11 (or macOS/Linux)
- Python 3.10–3.12 (64-bit)
- Node.js 18+ and npm
- MongoDB Atlas Free M0 Cluster (or local MongoDB 6.0+)

### 2.2 Environment Configuration

```powershell
cd "<project folder>"

# 1. Python venv (on D: drive, not C:)
python -m venv .venv
.\.venv\Scripts\python -m pip install --no-cache-dir -r requirements.txt

# 2. Environment variables
Copy-Item .env.example .env
# Edit .env:
# MONGO_URI=mongodb+srv://<user>:<pass>@<cluster>.mongodb.net/earthscape?tls=true
# MONGO_URI_FALLBACK=mongodb://127.0.0.1:27017/earthscape
# JWT_SECRET_KEY=your-random-secret-min-32-chars
# DB_NAME=earthscape

# 3. Verify DB connectivity
.\.venv\Scripts\python scripts\check_db.py

# 4. Frontend deps
cd frontend
npm install --no-audit --no-fund
cd ..

# 5. Run pipeline (one-time setup)
.\.venv\Scripts\python scripts\run_pipeline.py
```

### 2.3 Key Environment Variables (`.env`)

| Variable | Required | Description |
|----------|----------|-------------|
| `MONGO_URI` | Yes | **Primary** connection — Atlas (`mongodb+srv://…`) or local (`mongodb://127.0.0.1:27017/earthscape`). Pinged first at startup (3 s). |
| `MONGO_URI_FALLBACK` | No | **Fallback** connection, opened automatically when the primary ping fails (offline/viva networks blocking port 27017). |
| `JWT_SECRET_KEY` | Yes | Random string ≥32 chars for JWT signing. `backend/app.py` raises at startup if missing (the name must be exactly `JWT_SECRET_KEY`). |
| `DB_NAME` | No | Database name (default: `earthscape`); tests override to `earthscape_test` |
| `VITE_SHOW_DEMO_LOGIN` | No | `true`/`false` — shows demo credentials on login page |

---

## 3. Running the Pipeline

### 3.1 Full Pipeline (`scripts/run_pipeline.py`)
Executes all 7 stages sequentially, logs durations to `job_logs`:

| Stage | Script | Typical Duration | Output |
|-------|--------|------------------|--------|
| 1 | `data/generate_dataset.py` | 0.00s | `data/raw_climate.csv` (9,130 records, used existing) |
| 2 | `pipeline/clean_data.py` | 0.48s | `data/clean_data.csv` (9,130 clean, imputed counts logged) |
| 3 | `hadoop/partition_hdfs.py` | 0.10s | 25 partitions in `hadoop/hdfs_storage/` |
| 4 | `hadoop/run_mapreduce.py` | 0.18s | `data/aggregates.csv` (300 monthly aggregates) |
| 5 | `backend/init_db.py` | 1.45s | Atlas seeded: 11 collections, indexes, TTL, users |
| 6 | `ml/train_models.py` | 13.00s | ML outputs → Atlas (predictions, anomalies, correlations) |
| 7 | `pipeline/alert_engine.py` | 1.77s | 149 alerts at default thresholds |

**Sum of stage durations**: ~16.98s
**Total wall-clock time**: ~26.65s (includes Python/Flask startup, imports, and DB connection overhead between stages)

```powershell
.\.venv\Scripts\python scripts\run_pipeline.py
```

### 3.2 Individual Stage Re-runs
```powershell
# Re-run only ML models
.\.venv\Scripts\python -c "from ml.train_models import train_all_models; train_all_models()"

# Re-evaluate alerts after threshold change
.\.venv\Scripts\python -c "from pipeline.alert_engine import evaluate_alerts; evaluate_alerts()"
```

---

## 4. API Endpoint Table

All endpoints require `Authorization: Bearer <JWT>` except `/api/health`, `/api/auth/signup`, `/api/auth/login`.

| Method | Path | Auth | Role | Description | Response Key |
|--------|------|------|------|-------------|--------------|
| **Auth** |
| GET | `/api/health` | None | — | Health check | `{status: "ok"}` |
| POST | `/api/auth/signup` | None | — | Register Analyst | `{token, role: "Analyst"}` |
| POST | `/api/auth/login` | None | — | Login (Admin/Analyst) | `{token, role}` |
| GET | `/api/auth/me` | JWT | Any | Current user profile | `{username, role, ...}` (no password_hash) |
| POST | `/api/auth/create-admin` | JWT | Admin | Create Admin user | `{token, role: "Admin"}` |
| **Climate Data** |
| GET | `/api/climate/regions` | JWT | Any | Distinct region list | `{regions: [...]}` |
| GET | `/api/climate/data` | JWT | Any | Paginated readings (page, limit≤500, region, year) | `{data, page, limit, total}` |
| GET | `/api/climate/aggregates` | JWT | Any | Monthly aggregates (region optional) | `{aggregates: [...]}` |
| GET | `/api/climate/live` | JWT | Any | Latest live_readings (TTL) | `{live: [...]}` |
| GET | `/api/climate/stats` | JWT | Any | MongoDB aggregation stats (region optional) | `{stats: {...}}` |
| **ML** |
| GET | `/api/ml/predictions` | JWT | Any | Forecasts (region, page, limit) | `{predictions: [...]}` |
| GET | `/api/ml/anomalies` | JWT | Any | Anomalies (severity, region, page, limit) | `{anomalies: [...]}` |
| GET | `/api/ml/correlations` | JWT | Any | Pearson pairs | `{correlations: [...]}` |
| POST | `/api/ml/retrain` | JWT | Admin | Trigger full ML retrain | `{message: "..."}` |
| **Alerts** |
| GET | `/api/alerts/` | JWT | Any | Active breach alerts | `{alerts: [...]}` |
| GET | `/api/alerts/settings` | JWT | Any | Current thresholds | `{settings: [...]}` |
| PUT | `/api/alerts/settings` | JWT | Admin | Update threshold (key, value) | `{message: "..."}` |
| PUT | `/api/alerts/<id>/acknowledge` | JWT | Admin | Acknowledge alert | `{message: "..."}` |
| **Feedback** |
| POST | `/api/feedback/` | JWT | Any | Submit ticket (category, subject≤200, message≤2000) | `{id: "..."}` |
| GET | `/api/feedback/` | JWT | Admin | Triage queue (all tickets) | `{feedback: [...]}` |
| PUT | `/api/feedback/<id>/status` | JWT | Admin | Update status (OPEN/IN_PROGRESS/RESOLVED) | `{message: "..."}` |
| **Performance** |
| GET | `/api/performance/logs` | JWT | Admin | Job execution logs (limit) | `{logs: [...]}` |

---

## 5. ML Models — Simple Explanations

### 5.1 Linear Regression Forecasting (`ml/forecast.py`)
- **What**: Predicts temperature and rainfall for next 365 days per region
- **How**: Fits `sklearn.linear_model.LinearRegression` on historical daily data per region; adds sinusoidal seasonal component (sin/cos of day-of-year) to capture annual cycles
- **Output**: 3,650 records (5 regions × 365 days) → `predictions` collection
- **Retrain**: Admin clicks "Retrain" → re-fits on latest `climate_readings`

### 5.2 Isolation Forest Anomaly Detection (`ml/anomalies.py`)
- **What**: Finds extreme climate events (heatwaves, flash floods, CO2 spikes)
- **How**: 
  1. **Isolation Forest** (contamination=0.02, n_estimators=100): isolates outliers via random decision trees on [temperature, rainfall, CO2]
  2. **Z-Score** per metric: flags readings >2.5σ (temp), >2.8σ (rain), >3.0σ (CO2) from regional mean
  3. **Severity**: CRITICAL (≥3.2σ temp, ≥3.5σ rain), HIGH (≥2.5σ temp, ≥2.8σ rain), MODERATE (ISO Forest only)
- **Output**: 189 anomalies → `anomalies` collection

### 5.3 Pearson Correlation (`ml/correlations.py`)
- **What**: Quantifies linear relationships between variables
- **How**: `pandas.DataFrame.corr(method="pearson")` on [temperature, rainfall, CO2]
- **Pairs**: 3 global (CO2–Temp, Temp–Rain, CO2–Rain) + 5 regional CO2–Temp
- **Key Result**: Global CO2–Temperature r ≈ +0.3134 (weak-to-moderate positive)
- **Caveat**: Synthetic data generated with warming trend → correlation reflects generation logic, not physical proof

---

## 6. Extending the System

### 6.1 Add a New Region
1. Add region profile to `data/generate_dataset.py:REGION_PROFILES`
2. Re-run pipeline: `.\.venv\Scripts\python scripts\run_pipeline.py`
3. Map marker: add coordinates to `frontend/src/pages/Dashboard.jsx` (Leaflet markers array)

### 6.2 Add a New Climate Metric
1. Update data contract in `pipeline/clean_data.py` (contract_cols)
2. Extend mapper/reducer to emit new metric
3. Add ML handling in `ml/` scripts
4. Update API serialization in `backend/utils.py:serialize_doc`
5. Add chart in React page

### 6.3 Add a New ML Model
1. Create `ml/new_model.py` following pattern (load clean_data.csv → compute → save CSV → sync to Atlas)
2. Add route in `backend/routes/ml.py`
3. Add UI in `frontend/src/pages/MLInsights.jsx`

### 6.4 Add a New API Route
1. Create `backend/routes/new_feature.py` with Blueprint
2. Register in `backend/app.py` → `app.register_blueprint(bp, url_prefix="/api/new")`
3. Add RBAC decorator (`@admin_required` or `@analyst_required`)
4. Add service call in `frontend/src/services/api.js`
5. Create React page/component

---

## 7. Moving to a Real Hadoop Cluster

The current MapReduce implementation (`hadoop/mapper.py`, `hadoop/reducer.py`) is a **local Hadoop Streaming simulation**. To deploy on a real cluster:

### 7.1 Prerequisites
- Running Hadoop cluster (EMR, Dataproc, HDInsight, or on-prem)
- HDFS accessible
- Python 3.x on all nodes

### 7.2 Data Preparation
```bash
# Upload partitioned data to HDFS (maintains year=YYYY/region=REGION/ structure)
hdfs dfs -put -f hadoop/hdfs_storage /user/climate/hdfs_storage
```

### 7.3 Run MapReduce Job
```bash
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
    -input /user/climate/hdfs_storage \
    -output /user/climate/output \
    -mapper "python3 mapper.py" \
    -reducer "python3 reducer.py" \
    -file hadoop/mapper.py \
    -file hadoop/reducer.py
```

### 7.4 Verify Output
```bash
hdfs dfs -cat /user/climate/output/part-* | head -20
# Should show: region-year-month  avg_temp  min_temp  max_temp  total_rain  avg_co2
```

### 7.5 Notes
- **No code changes needed** — mapper.py reads stdin, reducer writes stdout
- **Partitioning preserved** — HDFS input paths match `year=YYYY/region=REGION/`
- **Scalability** — Mapper runs per input split; reducer parallelizes by key (region-month)
- **Cloud options**: AWS EMR, Google Dataproc, Azure HDInsight all support Streaming

---

## 8. Testing

### 8.1 API & Security Tests
```powershell
.\.venv\Scripts\python scripts\test_api.py
# 52 checks against isolated earthscape_test DB (seeded from backup/json_dump)
# Test DB dropped at end — production untouched
```

### 8.2 Backup/Restore Integrity
```powershell
.\.venv\Scripts\python scripts\test_backup_restore.py
# Exports JSON → restores to temp DB → compares all collection counts → drops temp DB
```

### 8.3 Manual Browser Checklist (16 points)
See `docs/test_cases_and_results.md` — covers auth, dashboard, ML, alerts, feedback, performance.

### 8.5 Formal Test Cases (23 cases)
See `docs/test_cases_and_results.md` — 23 formal test cases covering data imputation, MapReduce, HDFS partitioning, Atlas indexes/TTL, ML forecast/anomaly/correlation, alert thresholds, live feed, auth/RBAC, pagination, feedback validation, admin triage, pipeline logging, DB resilience, backup/restore. all 23 automated checks PASS after the local-MongoDB verification run on 2026-11-17 (TC-09 dynamic threshold sensitivity: 241 alerts at 40 °C vs 130 at 45 °C; TC-13 scrypt password hash confirmed with no plaintext field; TC-18 Leaflet markers/tiles rendered in a live browser).

### 8.4 Run Pipeline with Timing
```powershell
.\.venv\Scripts\python scripts\run_pipeline.py
# Logs each stage duration to job_logs collection
```

---

## 9. Deployment

### 9.1 One-Click Launcher (Development)
```powershell
.\scripts\start_all.bat
# Opens: Flask (127.0.0.1:5000), React (localhost:5173), prompts for live feed
```

### 9.2 Production Build
```powershell
cd frontend
npm run build
# Output: frontend/dist/ (static assets, code-split chunks)
# Serve via nginx/Apache or Flask's static file serving
```

### 9.3 Backup Strategy
```powershell
# Scheduled backup (Windows Task Scheduler / cron)
.\.venv\Scripts\python scripts\backup_mongodb.py
# Output: backup/json_dump/*.json + backup_manifest.json
# Portable to any MongoDB instance via restore_mongodb.py
```

### 9.4 Development-Only Scripts
The `scripts/dev_only/` directory contains one-off maintenance scripts not part of the normal pipeline:
- `cleanup_test_data.py` — deletes test users and feedback from production Atlas. **Use with extreme caution**; not run during normal operations.

---

## 10. Code Conventions

| Rule | Enforcement |
|------|-------------|
| **Pinned dependencies** | `requirements.txt` exact versions; `package.json` locked |
| **No global pip** | Always `.\.venv\Scripts\python -m pip install` |
| **Project-local isolation** | `.venv`, `node_modules`, all data inside project directory |
| **Secrets in `.env`** | Never commit `.env`; `.gitignored`; `.env.example` for template |
| **Password hashing** | scrypt only (Werkzeug 3.0 default) — never PBKDF2 |
| **Error handling** | DB failures → HTTP 503 JSON (`{"error": "Database service unavailable"}`), no credential leaks |
| **Pagination hard-cap** | `limit` clamped to 500 in `backend/utils.py:paginate_cursor` |
| **TTL protection** | `live_readings` TTL 2hr (expireAfterSeconds: 7200) — M0 quota safeguard |

---

*End of Developer Guide*