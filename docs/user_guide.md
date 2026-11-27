# EarthScape Climate Agency — User Guide

**Version**: 1.0 (2026-11-14)
**Audience**: Climate Analysts, Agency Administrators, Evaluators

---

## 1. Getting Started

### 1.1 Access the Application
1. Launch the application using `scripts\start_all.bat` (or manually start Flask on port 5000 and React on port 5173)
2. Open your browser to `http://localhost:5173`
3. You will see the login page

### 1.2 Demo Credentials

| Role | Username | Password | Access |
|------|----------|----------|--------|
| **Administrator** | `admin` | `Admin@123` | Full access: all dashboards, ML retrain, threshold editor, alert acknowledge, feedback queue, performance logs |
| **Analyst** | `analyst` | `Analyst@123` | Read-only: climate trends, ML forecasts, anomalies, alerts view, submit feedback |

> **Note**: The demo credentials helper box on the login page appears only when `VITE_SHOW_DEMO_LOGIN=true` is set in `frontend/.env`.

### 1.3 Role Differences

| Feature | Admin | Analyst |
|---------|-------|---------|
| Dashboard (KPIs, charts, map, live telemetry) | ✅ | ✅ |
| ML Insights (forecast, anomalies, correlation) | ✅ | ✅ |
| ML Model Retrain button | ✅ | ❌ (403) |
| Alerts: Threshold Editor | ✅ | ❌ (403) |
| Alerts: Acknowledge | ✅ | ❌ (403) |
| Feedback: Submit Ticket | ✅ | ✅ |
| Feedback: Admin Triage (OPEN/IN_PROGRESS/RESOLVED) | ✅ | ❌ (403) |
| Performance: Job Execution Logs | ✅ | ❌ (403) |

---

## 2. Dashboard Tour

After login, you land on the **Main Dashboard** (`/dashboard`).

### 2.1 KPI Metric Cards (Top Row)
Four cards show real-time aggregates (from 9,130 climate records):
- **Average Temperature** (°C) — mean across selected region/year
- **Average Rainfall** (mm) — mean across selected region/year
- **Average CO2** (ppm) — mean across selected region/year
- **Active Alerts** — count of ACTIVE threshold breaches

### 2.2 Filter Controls (Below KPIs)
- **Region Dropdown**: "All Regions" (default), or select one of 5 regions (Punjab, Sindh, Khyber Pakhtunkhwa, Balochistan, Gilgit-Baltistan)
- **Year Dropdown**: 2021–2025 (defaults to latest year)
- Changing filters updates all charts and KPIs instantly

### 2.3 Monthly Temperature Trendline (Recharts)
- Line chart showing monthly average temperature for selected region/year
- Hover for exact values
- Responsive resize

### 2.4 Comparative Regional Bar Chart
- Grouped bars: Average Temperature, Total Rainfall, Average CO2 per region
- Only visible when "All Regions" selected
- Data source: 300 monthly aggregates from MapReduce (5 regions × 60 months)

### 2.5 Regional Weather Stations Map (Leaflet + OpenStreetMap)
- 5 markers (one per region capital/center)
- Click a marker → popup shows latest temperature, rainfall, CO2 for that region
- Map tiles load from OpenStreetMap (free, no API key)

### 2.6 Real-Time Sensor Telemetry (Bottom Panel)
- **Green pulse indicator** = live feed active
- Table updates every **5 seconds** via polling `GET /api/climate/live`
- Shows: timestamp, region, temperature, rainfall, CO2
- Data sourced from `live_readings` collection (TTL 2-hour auto-expiry)

---

## 3. ML Insights (`/ml`)

### 3.1 Forecast Visualizer
- **Region Selector**: Choose one of 5 regions
- **365-Day Forward Forecast**: Line chart with predicted temperature and rainfall curves
- Seasonal sinusoidal pattern visible (Linear Regression with seasonal decomposition)
- Data: 3,650 predictions stored in `predictions` collection (5 regions × 365 days)

### 3.2 Anomaly Detection Table
- Paginated table (10 rows/page) of detected anomalies
- **Columns**: Date, Region, Metric, Value, Score, Severity (CRITICAL/HIGH/MODERATE badge)
- **Severity Filter**: Dropdown — "All", "Critical Only", "High Only", "Moderate Only"
- **Pagination**: Next / Previous buttons
- Data: 189 anomalies from Isolation Forest (contamination=0.02) + Z-score (|z|≥2.5)
- Missing values imputed during cleaning: Temperature=144, Rainfall=97, CO2=75 (regional-monthly median)

### 3.3 Correlation Matrix
- Pearson correlation coefficients for variable pairs
- **Global pairs**: CO2–Temperature (r ≈ +0.3134), Temperature–Rainfall, CO2–Rainfall
- **Regional pairs**: CO2–Temperature per region
- Green badge = positive, Red badge = negative
- **Interpretation**: Weak-to-moderate positive CO2–Temperature correlation reflects synthetic data generation with warming trend; does NOT prove physical greenhouse effect

### 3.4 Admin: Retrain ML Models
- **Button**: "🔄 Retrain ML Models (Admin)" — only visible to Admin
- Click → confirmation prompt → spinner "⏳ Retraining Models..." → green success notification
- Triggers `POST /api/ml/retrain` → re-runs all 3 ML scripts → syncs to Atlas

---

## 4. Alerts & Dynamic Thresholds (`/alerts`)

### 4.1 Environmental Threshold Rules (Admin Editable)
Four configurable thresholds (stored in Atlas `settings` collection):

| Threshold | Default | Unit | Description |
|-----------|---------|------|-------------|
| Temperature MAX | 42.0 | °C | Heatwave warning |
| Temperature MIN | -5.0 | °C | Severe frost warning |
| Rainfall MAX | 100.0 | mm | Flash flood deluge warning |
| CO2 MAX | 435.0 | ppm | Greenhouse gas ceiling |

**To edit (Admin only)**:
1. Change value in input field
2. Click **Save**
3. While saving, the button is disabled and shows a spinner (alert evaluation takes ~2 seconds)
4. Green alert: `Saved. N alerts match the new threshold`
5. Threshold is updated and alerts table reloads after evaluation completes

### 4.2 Active Breach Alerts Table
- **Columns**: Date, Region, Metric, Value, Rule, Severity, Status, Action
- **Status**: ACTIVE or ACKNOWLEDGED
- **Action (Admin)**: **Acknowledge** button → changes status to `ACKNOWLEDGED`
- **Important**: Saving a threshold change re-runs `evaluate_alerts()`, which deletes all alerts and recreates them with status `ACTIVE`. An acknowledged alert becomes `ACTIVE` again after any threshold save triggers re-evaluation.
- **After saving**: Lowering Temperature MAX from 42.0 → 40.0 increases alert count after ~2 seconds (tested: 149 → 241)

---

## 5. Feedback & Support Desk

### 5.1 User Feedback (`/feedback`) — All Roles
1. Select **Category**: Data Discrepancy, Bug Report, Feature Request, General Inquiry
2. Enter **Subject** (max 200 characters)
3. Enter **Message** (max 2000 characters)
4. Click **Submit Ticket**
5. Green success banner with **Ticket Reference ID**

### 5.2 Admin Feedback Triage (`/admin-feedback`) — Admin Only
- Table of all submitted tickets
- **Status Dropdown** per ticket: OPEN → IN_PROGRESS → RESOLVED
- Changes take effect immediately
- Analysts cannot access this page (403)

---

## 6. Performance Audit Logs (`/performance`) — Admin Only

- Table of pipeline job execution records from `job_logs` collection
- **Columns**: Job Name, Timestamp, Duration (seconds), Status (SUCCESS/FAILED), Details
- Shows all 7 pipeline stages + full pipeline runs
- Useful for verifying pipeline performance and debugging failures

---

## 7. Common Tasks

### 7.1 Reset Database for Fresh Demo
```powershell
# Option 1: Run full pipeline (regenerates everything)
.\.venv\Scripts\python scripts\run_pipeline.py

# Option 2: Restore from JSON backup
.\.venv\Scripts\python scripts\restore_mongodb.py
```

### 7.2 Backup Database
```powershell
.\.venv\Scripts\python scripts\backup_mongodb.py
# Output: backup/json_dump/*.json + backup/backup_manifest.json
```

### 7.3 Run Tests
```powershell
# API & Security tests (52 checks, isolated test DB)
.\.venv\Scripts\python scripts\test_api.py

# Backup/Restore integrity test
.\.venv\Scripts\python scripts\test_backup_restore.py
```

### 7.4 Start Live Sensor Feed (Optional)
```powershell
.\.venv\Scripts\python scripts\live_feed.py
# Emits readings every 3.5s; press Ctrl+C to stop
```

---

## 8. 10 Frequently Asked Questions (FAQs)

### Q1: Where does the climate data come from?
**A**: The dataset (9,130 records) is **100% synthetic**, generated by `data/generate_dataset.py` to model realistic regional baselines, seasonal cycles, and deliberate missing values/outliers for pipeline testing. No real satellite or weather station data is used.

### Q2: Is this a real Hadoop cluster?
**A**: No. MapReduce runs as a **local Hadoop Streaming simulation** (`python mapper.py | sort | python reducer.py`). The mapper and reducer scripts strictly follow the standard Hadoop Streaming stdin/stdout contract and can be deployed unchanged on a real Hadoop cluster via `hadoop jar hadoop-streaming.jar`.

### Q3: What does the correlation value (r ≈ +0.3134) mean?
**A**: It indicates a **weak-to-moderate positive correlation** between CO2 and temperature in our synthetic dataset. Because the data was generated with an underlying warming trend, this correlation reflects the mathematical properties of our synthetic model, **not empirical proof of the physical atmospheric greenhouse effect**.

### Q4: Why MongoDB instead of Impala/Hive?
**A**: The specification mentioned Impala/Hive; we replaced them with **MongoDB Atlas (free M0) + PyMongo Aggregation Pipelines**. This eliminates SQL servers, provides cloud-hosted TLS encryption, and runs on Windows/macOS without local RAM consumption. Aggregation pipelines (`$match`, `$group`, `$sort`, `$avg`) perform all analytical summarizations natively.

### Q5: How does the live sensor feed work without real sensors?
**A**: `scripts/live_feed.py` emits simulated readings every 3.5 seconds with random heat surges. Data is inserted into the `live_readings` collection with a **2-hour TTL index** (auto-expiry) to protect the Atlas M0 512 MB quota. The dashboard polls this endpoint every 5 seconds.

### Q6: Can I run this on a real Hadoop cluster?
**A**: Yes. Copy `hadoop/mapper.py` and `hadoop/reducer.py` to the cluster. Ensure input data is in HDFS at the same partition paths (`year=YYYY/region=REGION/`). Run via `hadoop jar hadoop-streaming.jar -mapper mapper.py -reducer reducer.py`. No code changes needed.

### Q7: What happens when the Atlas 512 MB limit is reached?
**A**: The **2-hour TTL index on `live_readings`** automatically expires old sensor documents. Historical collections (`climate_readings`, `aggregates`, `predictions`, `anomalies`, `correlations`) are pre-computed and compact. The system is designed to run indefinitely within the free tier.

### Q8: How do I reset the database for a fresh demo?
**A**: Run `.\.venv\Scripts\python scripts\run_pipeline.py` (full regeneration, ~26s) or `.\.venv\Scripts\python scripts\restore_mongodb.py` (restore from JSON backup, ~5s). Both recreate all collections from clean state.

### Q9: What are the demo login credentials?
**A**: 
- **Admin**: `admin` / `Admin@123` — full access
- **Analyst**: `analyst` / `Analyst@123` — read-only
Passwords are hashed with **scrypt** (Werkzeug 3.0 default), never stored in plaintext.

### Q10: How do I backup and restore the database?
**A**: 
- **Backup**: `.\.venv\Scripts\python scripts\backup_mongodb.py` → creates `backup/json_dump/*.json` + manifest
- **Restore**: `.\.venv\Scripts\python scripts\restore_mongodb.py` (targets `earthscape` by default) or specify `target_db_name`
- **Verify**: `.\.venv\Scripts\python scripts\test_backup_restore.py` → 100% document count match across all collections

---

## 9. Troubleshooting

| Issue | Resolution |
|-------|------------|
| "Database service unavailable" (HTTP 503) | Check `.env` MONGO_URI; verify Atlas cluster is running; check network/firewall |
| Timeout or ServerSelectionTimeoutError when connecting to MongoDB Atlas | Check Atlas Network Access (add your IP or 0.0.0.0/0), turn off VPN, try another network or a mobile hotspot, check firewall, and make sure the cluster is not paused |
| React build fails | `cd frontend && rm -rf node_modules package-lock.json && npm install --no-audit --no-fund` (React 19 + Vite) |
| Port 5000/5173 in use | Stop other processes; or edit `backend/app.py` (Flask port) and `frontend/vite.config.js` (Vite port) |
| Leaflet map markers missing | Ensure `frontend/public/marker-icon.png` exists (Vite asset fix applied) |
| Tests fail with 401/403 | Verify JWT_SECRET in `.env`; ensure test DB (`earthscape_test`) is seeded (runs automatically in `test_api.py`) |

---

*End of User Guide*