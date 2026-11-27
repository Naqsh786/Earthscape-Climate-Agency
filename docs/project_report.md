# EarthScape Climate Agency — Project Report

**Aptech Semester 6 Final eProject — Big Data: EarthScape Climate Agency**

---

## Abstract

EarthScape Climate Agency is a full-stack big data climate monitoring and predictive intelligence platform. It ingests climate telemetry from regional stations, processes records via a simulated Hadoop MapReduce streaming engine, stores analytics in MongoDB Atlas with self-cleaning TTL indexes, trains machine learning models for 365-day forecasting and anomaly detection, and provides an interactive React web dashboard. The entire stack is 100% free and open source: zero Docker, zero paid APIs, zero cloud bills. The project demonstrates end-to-end big data engineering — ingestion, distributed batch processing, cloud document storage, machine learning, real-time alerting, and interactive visualization — within academic constraints.

---

## 1. Problem Definition

Climate change monitoring requires processing vast amounts of heterogeneous data from satellites, weather stations, and environmental sensors. Traditional relational databases and proprietary analytics tools (Impala, Hive, Tableau) are costly and often incompatible with academic environments. The problem is to design a scalable, cost-free platform that can:

- Ingest historical and real-time climate data
- Process data using distributed batch computing patterns (MapReduce)
- Store and query analytics at scale
- Apply machine learning for trend forecasting and anomaly detection
- Deliver actionable insights through an interactive dashboard
- Operate entirely on free tiers and open-source tooling

---

## 2. Objectives and Scope

| Objective | Status |
|-----------|--------|
| Synthetic climate dataset generation (5 regions, 2021–2025) | Completed |
| Data cleaning with regional-monthly median imputation | Completed |
| Hadoop HDFS-style partitioning and MapReduce simulation | Completed |
| MongoDB Atlas storage with compound indexes and TTL protection | Completed |
| Machine learning: Linear Regression, Isolation Forest, Pearson correlation | Completed |
| Real-time alert engine with dynamic thresholds | Completed |
| Flask REST API with JWT authentication and RBAC | Completed |
| React 19 + Vite dashboard with Recharts and Leaflet | Completed |
| Comprehensive documentation and disaster recovery | Completed (Phase 9) |

**Scope limitations (honest disclosure):**
- Climate data is 100% synthetic (9,130 records) — generated to inject controlled missing values and outliers for pipeline testing
- Hadoop MapReduce runs as a local streaming simulation (`mapper.py | sort | reducer.py`); scripts adhere to stdin/stdout contract and deploy unchanged on a real cluster
- MongoDB Atlas M0 free tier (512 MB) constrains storage; protected by 2-hour TTL on live telemetry
- No real satellite, weather station, or IoT sensor integration

---

## 3. System Architecture

### 3.1 High-Level Component Diagram

```
┌─────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│ Data Sources    │────▶│ Ingestion &      │────▶│ HDFS Partition   │
│ (Synthetic Gen) │     │ Cleaning         │     │ (year/region)    │
└─────────────────┘     └──────────────────┘     └────────┬─────────┘
                                                          │
                              ┌───────────────────────────┘
                              ▼
                    ┌──────────────────┐     ┌──────────────────┐
                    │ Hadoop MapReduce │────▶│ Monthly          │
                    │ (Streaming Sim)  │     │ Aggregates (300) │
                    └──────────────────┘     └────────┬─────────┘
                                                      │
                              ┌───────────────────────┘
                              ▼
┌─────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│ Live Sensor     │────▶│ MongoDB Atlas    │◀───│ ML Pipeline      │
│ Simulator (3.5s)│     │ (11 collections) │    │ (Forecast/Anomaly)│
└─────────────────┘     └────────┬─────────┘     └──────────────────┘
                                 │
                    ┌────────────┴────────────┐
                    ▼                         ▼
         ┌──────────────────┐        ┌──────────────────┐
         │ Flask REST API   │        │ Alert Engine     │
         │ (JWT, RBAC)      │        │ (Dynamic Config) │
         └────────┬─────────┘        └──────────────────┘
                  │
                  ▼
         ┌──────────────────┐
         │ React 19 + Vite  │
         │ Dashboard        │
         └──────────────────┘
```

### 3.2 Data Flow (refer to DFD Level 0 and Level 1 in `docs/`)

- **External Users** (Admin, Analyst) authenticate via JWT, configure thresholds, view dashboards
- **Data Sources** feed raw telemetry (synthetic generator + live simulator)
- **System Boundary** encloses cleaning, partitioning, MapReduce, ML, alerts, API, and UI
- **Storage** includes HDFS-style partitioned files and MongoDB Atlas collections

---

## 4. Technology Choices and Justification

| Specification Requirement | Free/Open-Source Replacement | Rationale |
|---------------------------|------------------------------|-----------|
| Impala / Hive SQL Engine | **MongoDB Atlas + PyMongo Aggregation Pipelines** | Zero SQL servers; aggregation pipelines (`$match`, `$group`, `$sort`, `$avg`) perform all analytical summarizations natively in Python; Atlas provides cloud-hosted TLS encryption on free M0 tier |
| Tableau Desktop/Server | **React 19 + Vite + Recharts + Leaflet (OpenStreetMap)** | Tableau is proprietary paid software; React dashboard provides fully interactive, mobile-responsive web portal with role-based routing (Admin vs Analyst) impossible in standalone Tableau without server infrastructure |
| Apache Hadoop / HDFS / MapReduce Cluster | **Local Hadoop Streaming Simulation** | Full multi-node Hadoop/WSL2 not configured; mapper.py and reducer.py strictly follow stdin/stdout contract and run unchanged on real cluster via `hadoop jar hadoop-streaming.jar`; HDFS-style partitioning (`year=YYYY/region=REGION/`) simulated on local disk |
| Proprietary Authentication | **JWT + scrypt (Werkzeug 3.0 default)** | Memory-hard password hashing; stateless session auth; no credentials in code |
| Cloud Monitoring | **job_logs collection + manual checklist** | Pipeline stage durations logged to Atlas; 16-point browser test checklist |

---

## 5. Module Descriptions (9 Specification Modules)

### 5.1 User Authentication and Authorization
- **Files**: `backend/routes/auth.py`, `backend/utils.py`, `frontend/src/context/AuthContext.jsx`
- **Implementation**: Flask-JWT-Extended for token issuance/validation; scrypt password hashing (Werkzeug 3.0); role claim (`Admin`/`Analyst`) in JWT; decorators `@admin_required`, `@analyst_required` guard routes; public signup always creates `Analyst` role
- **Endpoints**: `POST /api/auth/signup`, `POST /api/auth/login`, `GET /api/auth/me`, `POST /api/auth/create-admin` (Admin only)
- **Tests**: 13 auth-related checks in `test_api.py` (duplicate 409, tampered JWT 401, RBAC 403, password hash never leaked)

### 5.2 Data Ingestion
- **Files**: `data/generate_dataset.py`, `scripts/live_feed.py`
- **Synthetic Generator**: 9,130 records across 5 regions (Punjab, Sindh, Khyber Pakhtunkhwa, Balochistan, Gilgit-Baltistan) from 2021-01-01 to 2025-12-31; seasonal sinusoidal temperature curves with 0.06°C/year warming trend; monsoon rainfall probability; CO2 rising at 2.3 ppm/year with seasonal uptake cycle; deliberate missing values (Temp=144, Rain=97, CO2=75) and outliers (heatwaves +8–15°C, flash floods +80–160mm)
- **Live Simulator**: Emits readings every 3.5 seconds with random heat surges; inserts into `live_readings` with 2-hour TTL auto-expiry

### 5.3 Data Storage
- **HDFS Partitioning** (`hadoop/partition_hdfs.py`): 25 partition folders (`hadoop/hdfs_storage/year=YYYY/region=REGION/data.csv`) containing 9,130 records
- **MongoDB Atlas** (`backend/db.py`, `backend/init_db.py`): 11 collections, compound index on `(region, date)`, 2-hour TTL index on `live_readings` (protects 512 MB M0 quota), idempotent seeding (re-runs skip duplicates)
- **Collections and Counts** (from backup manifest post-cleanup):
  - `climate_readings`: 9,130
  - `aggregates`: 300
  - `anomalies`: 189
  - `predictions`: 3,650
  - `correlations`: 8
  - `alerts`: 149
  - `settings`: 4
  - `users`: 2 (admin, analyst)
  - `feedback`: 0
  - `live_readings`: 1,213
  - `job_logs`: 14

### 5.4 Batch Processing (Hadoop MapReduce)
- **Files**: `hadoop/mapper.py`, `hadoop/reducer.py`, `hadoop/run_mapreduce.py`
- **Mapper**: Reads stdin, emits `region-month\tmetric` key-value pairs for temperature (avg/min/max), rainfall (sum), CO2 (avg)
- **Reducer**: Aggregates per key, outputs monthly summaries
- **Performance**: 300 monthly aggregates (5 regions × 60 months) in ~0.12 seconds
- **Contract Compliance**: Standard Hadoop Streaming stdin/stdout; deployable on real cluster without code changes

### 5.5 Real-Time Data Processing
- **Live Feed**: `scripts/live_feed.py` inserts telemetry every 3.5s into `live_readings`
- **TTL Auto-Expiry**: 2-hour index (`expireAfterSeconds: 7200`) prevents M0 quota exhaustion
- **Dashboard Polling**: React frontend polls `GET /api/climate/live` every 5 seconds

### 5.6 Machine Learning Models
- **Files**: `ml/forecast.py`, `ml/anomalies.py`, `ml/correlations.py`, `ml/train_models.py`
- **Linear Regression Forecasting**: 365-day forward forecast per region (3,650 total predictions) with sinusoidal seasonal decomposition; stored in `predictions` collection
- **Anomaly Detection**: Isolation Forest (contamination=0.02, n_estimators=100, random_state=42) combined with Z-scores (|z|≥2.5 for temperature, ≥2.8 for rainfall, ≥3.0 for CO2, ≥3.2 for temp CRITICAL, ≥3.5 for rain CRITICAL); 189 anomalies detected (CRITICAL/HIGH/MODERATE); stored in `anomalies` collection
- **Pearson Correlation**: 8 pairs (3 global + 5 regional CO2-temperature); global CO2–temperature r ≈ +0.3134 (weak-to-moderate positive); **this reflects synthetic data generation with warming trend, not empirical proof of physical greenhouse effect**; stored in `correlations` collection
- **Model Retraining**: Admin-only `POST /api/ml/retrain` re-runs all three ML scripts and syncs to Atlas

### 5.7 Data Visualization
- **Frontend Stack**: React 19 + Vite, pure CSS (no UI framework), Recharts 3.10, Leaflet 1.9 + OpenStreetMap
- **Pages**: Dashboard (KPIs, monthly trendlines, comparative bar charts, Leaflet markers, 5s live telemetry), ML Insights (forecast curves, paginated anomalies, correlation heatmap, Admin retrain), Alerts (threshold editor, breach table, Admin acknowledge), Feedback (user submit), Admin Feedback (triage OPEN/IN_PROGRESS/RESOLVED), Performance (job_logs audit trail)
- **Code Splitting**: React.lazy + Suspense for all pages; production build ~2.16s, zero errors

### 5.8 Notifications and Alerts
- **Files**: `pipeline/alert_engine.py`, `frontend/src/pages/Alerts.jsx`
- **Dynamic Thresholds**: Four rules (temperature_max=42.0°C, temperature_min=-5.0°C, rainfall_max=100mm, co2_max=435ppm) stored in Atlas `settings` collection; Admin updates via `PUT /api/alerts/settings` trigger immediate re-evaluation (~2 seconds)
- **Alert Evaluation**: Scans latest 5,000 readings from `climate_readings` and `live_readings`; 149 ACTIVE alerts at default thresholds after re-evaluation
- **Admin Acknowledgment**: `PUT /api/alerts/<id>/acknowledge` changes status to `ACKNOWLEDGED`

### 5.9 Feedback and Support
- **Files**: `backend/routes/feedback.py`, `frontend/src/pages/Feedback.jsx`, `frontend/src/pages/AdminFeedback.jsx`
- **User Submission**: Analyst posts category, subject (≤200 chars), message (≤2000 chars) → `POST /api/feedback/`
- **Admin Triage**: `GET /api/feedback/` lists all tickets; `PUT /api/feedback/<id>/status` transitions OPEN → IN_PROGRESS → RESOLVED; Analyst blocked (403)

---

## 6. Non-Functional Implementation

| Attribute | Implementation |
|-----------|----------------|
| **Performance** | `job_logs` collection records duration/status of all 7 pipeline stages (~26s total); Admin views via `/api/performance/logs` |
| **Data Security** | scrypt password hashing (Werkzeug 3.0); JWT tokens; `.env` for secrets (gitignored); zero credentials in code; DB errors return clean HTTP 503 JSON without leaking connection details |
| **Reliability** | Automated JSON backup (`scripts/backup_mongodb.py`) exports all 11 collections; restore verified 100% document count match; TTL index protects Atlas quota |
| **Scalability** | HDFS partitioning by year/region; MongoDB compound indexes; TTL self-cleaning; stateless Flask API horizontally scalable |
| **Standards Compliance** | WMO units (Celsius, mm, ppm); ISO 8601 dates; Pearson correlation methodology |

---

## 7. Test Data and Results

### 7.1 Automated Test Suite (`scripts/test_api.py`)
- **52 checks** across 7 categories (Health, Auth, Climate API, ML, Alerts, Feedback, Performance)
- **100% pass rate** against isolated `earthscape_test` database seeded from backup/json_dump; test database dropped at end
- **Key security validations**: duplicate signup 409, tampered JWT 401, RBAC 403, pagination hard-cap 500, input length limits 422, DB outage 503 no leak

### 7.2 Formal Test Cases (23 cases in `docs/test_cases_and_results.md`)
- Cover data imputation, MapReduce aggregation, HDFS partitioning, Atlas indexes/TTL, ML forecast/anomaly/correlation, alert thresholds, live feed, auth/RBAC, pagination limits, feedback validation, admin triage, pipeline logging, DB resilience, backup/restore
- Automated checks PASS (23 TCs: TC-01 through TC-23): **PASS (automated)**
- Re-verified end-to-end on 2026-11-17 against a local MongoDB 7.0.14 instance: 52/52 API checks, TC-09 dynamic threshold sensitivity (241 alerts at 40 °C vs 130 at 45 °C), TC-13 scrypt password hash inspection, TC-18 Leaflet markers rendered in a live browser

### 7.3 Manual Browser Checklist (16 points in `docs/test_cases_and_results.md`)
- Authentication role separation, Dashboard KPIs/filters/map/live telemetry, ML forecast/anomalies/correlation/retrain, Alerts threshold edit/acknowledge, Feedback submit/triage, Performance logs
- To be completed by the student during evaluation

### 7.4 Disaster Recovery
- `scripts/test_backup_restore.py`: exports JSON → restores to temp DB → compares all collection counts → drops temp DB
- **100% match** across all 11 collections (total documents per backup manifest)

---

## 8. Installation Instructions

### Prerequisites
- Windows 10/11 (or macOS/Linux)
- Python 3.10–3.12 (64-bit)
- Node.js 18+ and npm
- MongoDB Atlas Free M0 Cluster (or local MongoDB 6.0+)

### Setup Steps
```powershell
# 1. Open terminal in project directory
cd "<project folder>"

# 2. Create virtual environment and install dependencies
python -m venv .venv
.\.venv\Scripts\python -m pip install --no-cache-dir -r requirements.txt

# 3. Configure environment
Copy-Item .env.example .env
# Edit .env with your MONGO_URI (Atlas or local)

# 4. Verify database connectivity
.\.venv\Scripts\python scripts\check_db.py

# 5. Run full end-to-end data pipeline
.\.venv\Scripts\python scripts\run_pipeline.py

# 6. Install frontend dependencies
cd frontend
npm install --no-audit --no-fund
cd ..

# 7. Launch application (one-click)
.\scripts\start_all.bat
# Or manually: Terminal 1 -> .\.venv\Scripts\python backend\app.py
#              Terminal 2 -> cd frontend && npm run dev
#              Terminal 3 (optional) -> .\.venv\Scripts\python scripts\live_feed.py
```

### Demo Credentials
| Role | Username | Password | Access |
|------|----------|----------|--------|
| Administrator | `admin` | `Admin@123` | Full: all pages, ML retrain, threshold editor, alert acknowledge, feedback queue, performance logs |
| Analyst | `analyst` | `Analyst@123` | Read-only: dashboard, ML insights, alerts view, submit feedback |

---

## 9. Limitations

1. **Synthetic Data Only**: 9,130 records generated with known statistical properties; not real satellite or weather station data
2. **Local Hadoop Simulation**: MapReduce runs as `python mapper.py | sort | python reducer.py`; not a distributed cluster
3. **Atlas M0 Quota**: 512 MB limit mitigated by TTL index on `live_readings` (2-hour auto-expiry)
4. **No Real-Time Ingestion**: Live feed is a simulator emitting every 3.5s; no MQTT/Kafka/HTTP ingestion from actual sensors
5. **Single-Tenant**: No multi-organization isolation; single `earthscape` database
6. **CPU-Only ML**: scikit-learn models run on CPU; no GPU acceleration
7. **Free Tier Constraints**: No paid APIs, no Docker, no cloud billing — by design

---

## 10. Future Work

1. **Real Hadoop Cluster Deployment**: Provision EMR/Dataproc/HDInsight; deploy existing mapper.py/reducer.py unchanged
2. **Real Data Ingestion**: Integrate NOAA, ECMWF, OpenWeatherMap APIs; add MQTT listener for IoT sensors
3. **Advanced ML**: LSTM/Prophet for time-series forecasting; ensemble anomaly detection; regional downscaling
4. **Kubernetes Orchestration**: Helm charts for Flask, React, MongoDB; GitOps with ArgoCD/Flux
5. **Multi-Tenant SaaS**: Row-level security, tenant-scoped queries, shared-schema isolation
6. **Enhanced Visualization**: 3D globe (Cesium/Deck.gl), animated wind/temperature layers, comparative scenario modeling
7. **Compliance**: GDPR/CCPA data handling, audit logging, SOC 2 readiness

---

*End of Project Report*