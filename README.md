# 🌍 EarthScape Climate Agency

### Big Data & Climate Monitoring Platform

**Aptech ADSE — Semester 6 Final eProject (Big Data)**

A full-stack climate intelligence platform that ingests regional climate telemetry, processes it through a Hadoop Streaming (MapReduce) pipeline, stores time-series analytics in MongoDB, trains machine learning models for 365-day forecasting and anomaly detection, and serves everything through an interactive React dashboard.

<p>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10--3.13-3776AB?logo=python&logoColor=white">
  <img alt="Flask" src="https://img.shields.io/badge/Flask-3.0-000000?logo=flask&logoColor=white">
  <img alt="React" src="https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black">
  <img alt="Vite" src="https://img.shields.io/badge/Vite-8-646CFF?logo=vite&logoColor=white">
  <img alt="MongoDB" src="https://img.shields.io/badge/MongoDB-Atlas%20%2F%20Local-47A248?logo=mongodb&logoColor=white">
  <img alt="Hadoop" src="https://img.shields.io/badge/Hadoop-Streaming-66CCFF?logo=apachehadoop&logoColor=black">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-blue">
</p>

---

## 📸 Screenshots

| Login | Dashboard |
|---|---|
| ![Login page](docs/screenshots/01_login.png) | ![Dashboard](docs/screenshots/02_dashboard.png) |

| Analytics & Charts | Live Telemetry Feed |
|---|---|
| ![Dashboard charts](docs/screenshots/02b_dashboard_charts.png) | ![Live feed](docs/screenshots/02c_dashboard_live.png) |

| ML Insights | Alerts & Thresholds |
|---|---|
| ![ML insights](docs/screenshots/03_ml_insights.png) | ![Alerts](docs/screenshots/04_alerts.png) |

More screenshots — feedback queue, audit trail and code walkthroughs — are in [`docs/screenshots/`](docs/screenshots/).

---

## ✨ Key Features

- **Role-based access control** — Administrator and Analyst roles enforced end-to-end with JWT and Flask decorators.
- **Hadoop MapReduce aggregation** — genuine Streaming `mapper.py | sort | reducer.py` contract over partitioned HDFS-style storage (`year=/region=`).
- **365-day climate forecasting** — Linear Regression on seasonality features, plus Pearson correlation analysis across regions and variables.
- **Anomaly detection** — Isolation Forest combined with a z-score rule, each result carrying a severity badge.
- **Dynamic alerting** — thresholds stored in the database and editable at runtime; the alert engine re-evaluates every batch.
- **Live telemetry stream** — background sensor generator writing to MongoDB with a 2-hour TTL index that keeps the free Atlas tier from overflowing.
- **Dual-mode database** — Atlas primary with automatic local MongoDB fallback, so the demo works on restricted campus networks and offline vivas.
- **Fully documented** — report, DFDs, test cases, user guide, viva sheet and status reports under [`docs/`](docs/).

---

## 🧱 Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React 19, Vite 8, React Router 7, Recharts 3, Leaflet / React-Leaflet (OpenStreetMap), pure CSS |
| **Backend** | Flask 3, Flask-JWT-Extended, Flask-CORS, Werkzeug (scrypt password hashing) |
| **Database** | MongoDB Atlas (free M0) with automatic local MongoDB 6/7 fallback |
| **Big Data** | Hadoop Streaming pattern — mapper, sort/shuffle, reducer, HDFS-style partitioning |
| **ML / Analytics** | pandas, NumPy, scikit-learn (Linear Regression, Isolation Forest), Pearson correlation |
| **Tooling** | Python `venv`, npm, batch/PowerShell launchers — **100% free and open source, no paid APIs** |

---

## 🚀 Quick Start (Windows)

> **Prerequisites:** Python 3.10–3.13 (3.12 recommended) and Node.js 18+ with npm.

```bat
git clone <your-repo-url>
cd earthscape-climate-agency
```

1. **Configure secrets** — copy the template and fill in your values:
   ```bat
   copy .env.example .env
   ```
   | Variable | Purpose |
   |---|---|
   | `MONGO_URI` | Primary MongoDB Atlas connection string (`mongodb+srv://…`). Leave the placeholders to skip Atlas. |
   | `MONGO_URI_FALLBACK` | Local MongoDB used automatically when the primary is unreachable. |
   | `JWT_SECRET_KEY` | Signing key for auth tokens — the backend refuses to start without it. |

2. **Launch everything** — double-click **`RUN_PROJECT.bat`** (or run it from a terminal):
   ```bat
   RUN_PROJECT.bat
   ```
   The first run creates `.venv`, installs `requirements.txt`, and runs `npm install` for the frontend. After that it starts the API and the dev server.

3. **Open the app** — browse to **http://localhost:5173** and sign in.

4. **Stop everything** — double-click **`STOP_PROJECT.bat`**.

The repository ships **no** `.venv`, **no** `node_modules` and **no** `.env`. Everything is built on first launch, so the project runs on any machine with Python and Node installed.

### Demo accounts

| Role | Username | Password | Scope |
|---|---|---|---|
| **Administrator** | `admin` | `Admin@123` | Full dashboard, ML retrain, threshold editing, alert acknowledgement, feedback triage, performance logs |
| **Analyst** | `analyst` | `Analyst@123` | Read-only dashboards, ML forecast & anomalies, alerts, support tickets |

> Change `JWT_SECRET_KEY` and these passwords before any real deployment.

---

## 🛠️ Manual Setup

<details>
<summary><b>Step-by-step (backend, pipeline, frontend)</b></summary>

```bash
# 1. Python environment
python -m venv .venv
.venv\Scripts\python -m pip install --no-cache-dir -r requirements.txt

# 2. Environment file
copy .env.example .env      # then edit .env

# 3. Verify the database connection
.venv\Scripts\python scripts\check_db.py

# 4. Run the full data pipeline (clean -> Hadoop -> seed -> ML -> alerts)
.venv\Scripts\python scripts\run_pipeline.py

# 5. Frontend dependencies
cd frontend
npm install --no-audit --no-fund
cd ..

# 6. Start backend and frontend in separate terminals
.venv\Scripts\python backend\app.py      # http://127.0.0.1:5000
cd frontend && npm run dev               # http://localhost:5173
```

Optional — start the live sensor stream in a third terminal:

```bash
.venv\Scripts\python scripts\live_feed.py
```

</details>

### Offline / no-Atlas mode

If Atlas is blocked by the network (common on campus Wi-Fi) or you need a fully offline demo:

1. Download the MongoDB Community **ZIP** build and extract it so that `.local-mongo\mongodb\bin\mongod.exe` exists.
2. Start it: `scripts\start_local_mongodb.bat`
3. Load data: `.venv\Scripts\python scripts\restore_mongodb.py`
4. Run the app normally — the dual-mode connector handles the rest and logs which database it used.

---

## 🏗️ Architecture

```text
┌──────────────────────────────────────────────────────────────────────┐
│  React 19 + Vite Dashboard (localhost:5173)                          │
│  Dashboard · ML Insights · Alerts · Feedback · Admin · Performance   │
└───────────────────────────────┬──────────────────────────────────────┘
                                │  JWT (Axios interceptor, 401 -> login)
┌───────────────────────────────▼──────────────────────────────────────┐
│  Flask REST API (127.0.0.1:5000)                                     │
│  auth · climate · ml · alerts · feedback · performance               │
│  RBAC decorators · scrypt hashing · cursor pagination                │
└───────────────────────────────┬──────────────────────────────────────┘
                                │  PyMongo (TLS via certifi)
        ┌───────────────────────▼───────────────────────┐
        │  MongoDB — Atlas primary -> local fallback    │
        │  readings · aggregates · predictions ·        │
        │  anomalies · alerts · live_readings (TTL) ·   │
        │  users · feedback · settings · job_logs       │
        └───────────────────────▲───────────────────────┘
                                │  batch load
┌───────────────────────────────┴──────────────────────────────────────┐
│  Data Pipeline (scripts/run_pipeline.py)                             │
│  generate -> clean/impute -> HDFS partitions -> MapReduce -> ML -> alerts │
└──────────────────────────────────────────────────────────────────────┘
```

Deeper diagrams (DFD Level 0/1 and system flowchart) live in [`docs/diagrams.md`](docs/diagrams.md); the full report is [`docs/project_report.md`](docs/project_report.md).

---

## 🔄 Data Pipeline

`scripts/run_pipeline.py` orchestrates every stage and records each run in the `job_logs` collection (visible in the Performance page).

| # | Stage | Module | Output |
|---|---|---|---|
| 1 | Dataset generation | `data/generate_dataset.py` | 9,130 raw climate records |
| 2 | Cleaning & imputation | `pipeline/clean_data.py` | Missing temperature, rainfall and CO₂ filled |
| 3 | HDFS-style partitioning | `hadoop/partition_hdfs.py` | 25 `year=/region=` partitions |
| 4 | MapReduce aggregation | `hadoop/run_mapreduce.py` | 300 monthly regional aggregates |
| 5 | Database seeding | `backend/init_db.py` | Collections + demo users + TTL index |
| 6 | ML training | `ml/train_models.py` | 3,650 forecasts, 189 anomalies, 8 correlation pairs |
| 7 | Alert evaluation | `pipeline/alert_engine.py` | Dynamic-threshold alerts (149 active) |

### Hadoop usage — honest wording

The project implements the **Hadoop Streaming contract**: `mapper.py` reads `key<TAB>value` lines from stdin and emits intermediate pairs, which are sorted/shuffled and consumed by `reducer.py`. Partitioning mirrors the HDFS layout (`year=2021/region=Punjab/data.csv`). The same scripts can be submitted unchanged to a real cluster (`hadoop jar hadoop-streaming.jar -mapper mapper.py -reducer reducer.py`); `hadoop/submit_hadoop_cluster.sh` is provided for that case.

The demo runs the identical mapper/reducer locally, so no Hadoop cluster is required. See [`docs/hadoop_documentation_wording.md`](docs/hadoop_documentation_wording.md) for the exact phrasing used in the report.

---

## 🔌 API Reference

Base URL: `http://127.0.0.1:5000/api` — all private routes require `Authorization: Bearer <token>`.

<details>
<summary><b>Auth</b></summary>

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/auth/signup` | Public | Register an analyst account |
| POST | `/auth/login` | Public | Returns a JWT |
| GET | `/auth/me` | Any user | Current profile |
| POST | `/auth/create-admin` | Admin | Promote/create an admin |

</details>

<details>
<summary><b>Climate data</b></summary>

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| GET | `/climate/regions` | Any user | List monitored regions |
| GET | `/climate/data` | Any user | Paginated raw readings with filters |
| GET | `/climate/aggregates` | Any user | Monthly MapReduce aggregates |
| GET | `/climate/live` | Any user | Recent live telemetry (TTL window) |
| GET | `/climate/stats` | Any user | Dashboard KPI summary |

</details>

<details>
<summary><b>Machine learning</b></summary>

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| GET | `/ml/predictions` | Any user | 365-day forecast series |
| GET | `/ml/anomalies` | Any user | Paginated Isolation Forest anomalies |
| GET | `/ml/correlations` | Any user | Pearson correlation matrix |
| POST | `/ml/retrain` | Admin | Retrain models on current data |

</details>

<details>
<summary><b>Alerts, feedback, performance</b></summary>

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| GET | `/alerts` | Any user | Alert list with severity |
| PATCH | `/alerts/<id>/acknowledge` | Admin | Acknowledge an alert |
| GET/PUT | `/alerts/settings` | Admin | Read/update dynamic thresholds |
| POST | `/feedback` | Any user | Submit a support ticket |
| GET | `/feedback` | Admin | List tickets |
| PATCH | `/feedback/<id>` | Admin | Update ticket status |
| GET | `/performance` | Admin | Pipeline/ML job audit trail |

</details>

Response shape for auth: `{ "token": "…", "user": { … } }`. Errors always return JSON `{ "error": "…" }` — no stack traces or credentials.

---

## 📁 Project Structure

```text
earthscape-climate-agency/
├── backend/            # Flask app factory, PyMongo layer, JWT/RBAC routes
│   └── routes/         # auth, climate, ml, alerts, feedback, performance
├── frontend/           # React 19 + Vite dashboard (contexts, pages, components)
│   └── src/pages/      # Dashboard, MLInsights, Alerts, Feedback, Admin*, Login, Signup
├── pipeline/           # Cleaning/imputation and dynamic alert engine (+ config.json)
├── hadoop/             # mapper.py, reducer.py, HDFS partitioning, cluster submit script
├── ml/                 # Forecast, anomaly detection, correlation, training entrypoint
├── data/               # Generated dataset + pipeline output CSVs
├── docs/               # Report, diagrams, guides, tests, screenshots, viva sheet
├── scripts/            # Pipeline runner, DB checks, backup/restore, live feed, launchers
├── spec/               # Official Aptech eProject specification documents
├── .env.example        # Configuration template (real .env is never committed)
├── RUN_PROJECT.bat     # One-click start
└── STOP_PROJECT.bat    # One-click stop
```

---

## 🧪 Verification

The system was validated end-to-end on a clean checkout:

- **52/52 API tests passing** — auth, RBAC, pagination clamping, input validation, threshold edits, feedback transitions, JWT tampering (`scripts/test_api.py`).
- **Backup/restore integrity** — 100% document-count match across all 11 collections (`scripts/test_backup_restore.py`).
- **Frontend production build** — `npm run build` completes with zero errors.
- **Database failure handling** — returns a clean HTTP 503 JSON instead of crashing or leaking credentials.
- **Security scan** — no secrets committed; `.env`, `.venv` and `node_modules` are git-ignored.

Reproduce:

```bash
.venv\Scripts\python scripts\test_api.py
.venv\Scripts\python scripts\test_thresholds.py
.venv\Scripts\python scripts\test_backup_restore.py
```

Detailed results and the manual browser checklist: [`docs/test_cases_and_results.md`](docs/test_cases_and_results.md).

---

## 📚 Documentation

| Document | What's inside |
|---|---|
| [`project_report.md`](docs/project_report.md) | Full report — problem, architecture, modules, testing |
| [`diagrams.md`](docs/diagrams.md) | DFD Level 0/1 and system flowchart (Mermaid) |
| [`user_guide.md`](docs/user_guide.md) | Step-by-step usage and FAQs |
| [`developer_guide.md`](docs/developer_guide.md) | Code layout, conventions, extension points |
| [`mongodb_schema.md`](docs/mongodb_schema.md) | Collections, indexes, TTL policy |
| [`test_cases_and_results.md`](docs/test_cases_and_results.md) | Test matrix and evidence |
| [`viva_cheatsheet.md`](docs/viva_cheatsheet.md) | 30 likely viva questions with answers |
| [`assumptions.md`](docs/assumptions.md) | Data and design assumptions |
| [`team_roles_and_contribution.md`](docs/team_roles_and_contribution.md) | Group responsibilities |
| [`status_report_1.md`](docs/status_report_1.md) · [`status_report_2.md`](docs/status_report_2.md) | Progress reports |

---

## 🩺 Troubleshooting

| Symptom | Cause & fix |
|---|---|
| `check_db.py` times out | Atlas IP allowlist — add `0.0.0.0/0` in Atlas → Network Access, wait a minute, retry. |
| Still timing out | Network blocks port 27017 (campus Wi-Fi). Use the local MongoDB offline mode above. |
| `KeyError: JWT_SECRET_KEY` | `.env` missing or incomplete — copy `.env.example` and set the key. |
| Frontend cannot reach the API | Backend must be on `127.0.0.1:5000` and frontend on `localhost:5173` (CORS is restricted to these origins). |
| Port already in use | Run `STOP_PROJECT.bat`, then start again. |
| `pandas`/`numpy` tries to compile | You're on an unsupported Python version — use 3.10–3.13. |

---

## ⚠️ Security Notes

- `.env` holds database URIs and the JWT secret and is **git-ignored** — never commit it.
- Passwords are hashed with **scrypt** (Werkzeug default); plaintext is never stored or logged.
- Database logs mask credentials; `.env.example` contains placeholders only.
- CORS is limited to the two development origins.
- Demo credentials exist for evaluation purposes — rotate them before any real deployment.

---

## 👥 Team

**ADSE — Batch/Group A, Semester 6 (Big Data)**

| Member | Responsibility |
|---|---|
| Group A | Data pipeline, Hadoop MapReduce, backend API, frontend dashboard, ML modules, documentation & testing |

Update the table above with individual names and roll numbers before publishing.

---

## 📄 License

Released under the **MIT License** — free to use, study and modify for academic purposes.

---

<p align="center"><i>EarthScape Climate Agency — turning raw climate telemetry into decisions.</i></p>
