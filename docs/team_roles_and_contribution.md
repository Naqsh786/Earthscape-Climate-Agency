# Team Roles & Contribution Record

**Project:** Big Data — EarthScape Climate Agency
**Programme:** Aptech eProject — Semester 6
**Batch / Group:** `[BATCH]` / `[GROUP]`
**Centre:** `[Centre Name]`
**Repository / submission folder:** `BATCH_GROUP_BigData_EarthScape_Climate_Agency.zip`

> Fill the `[Member n — Full Name]` placeholders and the enrolment numbers below before submitting.
> Every module listed here is implemented and verifiable in the submitted code — the "Where the work lives" column is
> what an evaluator will open to check it.

---

## 1. Group Members

| # | Name | Enrolment No. | Primary role |
|:-:|:-----|:--------------|:-------------|
| 1 | `[Member 1 — Full Name]` | `[Enrolment No.]` | Front-End Engineering (React UI) |
| 2 | `[Member 2 — Full Name]` | `[Enrolment No.]` | Back-End API & Security |
| 3 | `[Member 3 — Full Name]` | `[Enrolment No.]` | Data Ingestion & Ingestion Quality |
| 4 | `[Member 4 — Full Name]` | `[Enrolment No.]` | Big Data Storage & MapReduce |
| 5 | `[Member 5 — Full Name]` | `[Enrolment No.]` | Database Engineering & Disaster Recovery |
| 6 | `[Member 6 — Full Name]` | `[Enrolment No.]` | Machine Learning & Alerting |
| 7 | `[Member 7 — Full Name]` | `[Enrolment No.]` | Integration, QA & Documentation |

---

## 2. Module Ownership

### Member 1 — Front-End Engineering (React UI)
**Spec modules owned:** Data Visualization (interactive dashboards, charts, maps, admin screens)

| Responsibility | Where the work lives |
|---|---|
| React 19 + Vite application shell, routing, role-based protected routes | `frontend/src/App.jsx`, `frontend/src/components/ProtectedRoute.jsx` |
| Login / Signup screens and auth context | `frontend/src/pages/Login.jsx`, `frontend/src/pages/Signup.jsx`, `frontend/src/context/AuthContext.jsx` |
| Climate dashboard: KPI cards, Recharts trend lines, Leaflet OpenStreetMap stations, 5-second live telemetry table | `frontend/src/pages/Dashboard.jsx` |
| ML Insights screen: 365-day forecast curves, anomaly table with severity filters, Pearson correlation matrix, admin retrain button | `frontend/src/pages/MLInsights.jsx` |
| Alerts screen: alert table, acknowledge action, dynamic threshold editor | `frontend/src/pages/Alerts.jsx` |
| Axios API client: base URL, JWT bearer interceptor, automatic logout on 401 | `frontend/src/api/axios.js` |
| Feedback screens: user ticket form and admin triage queue | `frontend/src/pages/Feedback.jsx`, `frontend/src/pages/AdminFeedback.jsx` |
| Performance/audit log viewer | `frontend/src/pages/Performance.jsx` |
| Lazy-loaded routes (code splitting), responsive CSS, navigation shell | `frontend/src/App.css`, `frontend/src/index.css`, `frontend/src/components/Navbar.jsx` |

### Member 2 — Back-End API & Security
**Spec modules owned:** User Authentication & Authorization; Feedback & Support (service layer)

| Responsibility | Where the work lives |
|---|---|
| Flask application factory, CORS, centralised error handling, clean HTTP 503 on database outage | `backend/app.py` |
| JWT issuance/validation, 8-hour tokens, signup/login/me/create-admin | `backend/routes/auth.py` |
| scrypt password hashing, role claims, `@admin_required` / `@analyst_required` guards | `backend/routes/auth.py`, `backend/utils.py` |
| Climate read APIs: regions, paginated data, aggregates, live telemetry, aggregation stats | `backend/routes/climate.py` |
| Feedback API: submit (200/2000 char limits), admin queue, status transitions | `backend/routes/feedback.py` |
| Dual database connection layer (Atlas primary, local fallback, TLS handling) | `backend/db.py` |
| Performance log API (admin only) | `backend/routes/performance.py` |

### Member 3 — Data Ingestion & Ingestion Quality
**Spec modules owned:** Data Ingestion (historical + real-time); missing-data handling

| Responsibility | Where the work lives |
|---|---|
| Synthetic climate dataset generator (5 regions, 2021–2025, 9,130 records, seasonal curves, warming trend, monsoon logic, CO₂ rise) | `data/generate_dataset.py` |
| Deliberate data-quality faults (missing temperature/rainfall/CO₂, heatwave and flood outliers) for pipeline testing | `data/generate_dataset.py` |
| Cleaning & imputation engine using regional-monthly median baselines | `pipeline/clean_data.py`, `pipeline/config.json` |
| Real-time sensor stream simulator (3.5 s interval, heat-surge spikes, TTL-protected inserts) | `scripts/live_feed.py` |

### Member 4 — Big Data Storage & MapReduce
**Spec modules owned:** Data Storage (HDFS partitioning); Data Processing (MapReduce)

| Responsibility | Where the work lives |
|---|---|
| HDFS-style partition writer (`year=YYYY/region=REGION/data.csv`, 25 partitions) | `hadoop/partition_hdfs.py`, `hadoop/hdfs_storage/` |
| Hadoop Streaming mapper (stdin/stdout contract, monthly key emission) | `hadoop/mapper.py` |
| Hadoop Streaming reducer (per-key aggregation of temperature/rainfall/CO₂) | `hadoop/reducer.py` |
| Local streaming runner reproducing `mapper | sort | reducer`, producing 300 monthly aggregates | `hadoop/run_mapreduce.py` |
| Real-cluster submission script for a genuine Hadoop deployment | `hadoop/submit_hadoop_cluster.sh` |

### Member 5 — Database Engineering & Disaster Recovery
**Spec modules owned:** Data Storage (MongoDB layer); Data Security; Backup & Restore

| Responsibility | Where the work lives |
|---|---|
| PyMongo connection layer supporting Atlas (TLS/certifi) and local MongoDB | `backend/db.py` |
| Schema/index design: compound `region+date`, `region+year_month`, alert status index, unique username/email/settings keys | `backend/init_db.py` |
| 2-hour TTL index on `live_readings` to protect the free 512 MB tier | `backend/init_db.py` |
| Idempotent seeding of readings, aggregates, demo users and threshold settings | `backend/init_db.py` |
| Portable JSON backup (11 collections + manifest) and restore utility | `scripts/backup_mongodb.py`, `scripts/restore_mongodb.py`, `backup/` |
| Connection diagnostics and restore verification | `scripts/check_db.py`, `scripts/test_backup_restore.py` |

### Member 6 — Machine Learning & Alerting
**Spec modules owned:** Machine Learning Models; Notifications & Alerts

| Responsibility | Where the work lives |
|---|---|
| Linear Regression trend forecasting with seasonal decomposition (365 days × 5 regions) | `ml/forecast.py` |
| Anomaly detection (Isolation Forest + Z-score ≥ 2.5) with severity classification | `ml/anomalies.py` |
| Pearson correlation analysis across climate variables | `ml/correlations.py` |
| Model training/retraining entry point used by the admin retrain endpoint | `ml/train_models.py` |
| Threshold-driven alert engine with dynamic settings (temperature min/max, rainfall, CO₂) | `pipeline/alert_engine.py` |
| Alert API: list, acknowledge (admin), threshold read/update (admin) | `backend/routes/alerts.py` |
| ML API: predictions, anomaly filtering, correlations, admin retrain endpoint | `backend/routes/ml.py` |
| Threshold sensitivity verification (241 alerts at 40 °C vs 130 at 45 °C) | `scripts/test_thresholds.py` |

### Member 7 — Integration, QA & Documentation
**Spec modules owned:** Performance Monitoring; Documentation; Packaging & Demo

| Responsibility | Where the work lives |
|---|---|
| End-to-end pipeline orchestrator (7 stages, job_logs recording) | `scripts/run_pipeline.py`, `scripts/run_pipeline.bat` |
| Automated API/security test suite (52 checks, 100% passing) | `scripts/test_api.py` |
| Formal test cases, results and manual browser checklist | `docs/test_cases_and_results.md` |
| One-click launchers (Windows batch + PowerShell) and local MongoDB offline mode | `scripts/start_all.bat`, `scripts/start_all.ps1`, `scripts/start_local_mongodb.bat` |
| Project report, DFDs, flowcharts, user guide, developer guide, viva notes | `docs/project_report.md`, `docs/diagrams.md`, `docs/user_guide.md`, `docs/developer_guide.md` |
| Status reports, feedback form drafts and submission packaging | `docs/status_report_1.md`, `docs/status_report_2.md`, `docs/feedback_form_draft.md`, `scripts/make_zip.py` |
| Demonstration video script and recording | `docs/video_demonstration_script.md` |

---

## 3. Coverage of the Nine Specification Modules

| # | Spec module | Owner | Status |
|:-:|:------------|:------|:------:|
| 1 | User Authentication & Authorization | Member 2 (+ Member 1 UI) | Complete |
| 2 | Data Ingestion | Member 3 | Complete |
| 3 | Data Storage (HDFS + MongoDB) | Member 4 (+ Member 5) | Complete |
| 4 | Data Processing (MapReduce) | Member 4 | Complete |
| 5 | Real-time Data Processing | Member 3 (+ Member 6 alerts) | Complete |
| 6 | Machine Learning Models | Member 6 | Complete |
| 7 | Data Visualization | Member 1 | Complete |
| 8 | Notifications & Alerts | Member 6 | Complete (in-app) |
| 9 | Feedback & Support | Member 2 (+ Member 1 UI) | Complete |

Non-functional requirements: performance monitoring (Member 7, `job_logs`), data security (Member 2 + Member 5),
reliability/backup (Member 5), scalability design (Member 4 + Member 5, documented in `docs/developer_guide.md`),
documentation (Member 7) — all addressed; explicit limitations are listed in `docs/requirements_checklist.md` §4.

---

## 4. Shared Responsibilities

| Activity | Members involved |
|---|---|
| Weekly status reports (2 submissions) | Member 7 (compiles), all members (inputs) |
| Integration testing of frontend against live API | Member 1, Member 2, Member 7 |
| Viva preparation | All members (question bank: `docs/viva_cheatsheet.md`) |
| Demo video | Member 1 (UI walkthrough), Member 7 (narration and recording) |
| Final packaging and single-submission check | Member 7 |

---

## 5. Sign-off

We confirm the module ownership recorded above reflects the work included in this submission.

| Member | Signature | Date |
|:-------|:----------|:-----|
| `[Member 1 — Full Name]` | | |
| `[Member 2 — Full Name]` | | |
| `[Member 3 — Full Name]` | | |
| `[Member 4 — Full Name]` | | |
| `[Member 5 — Full Name]` | | |
| `[Member 6 — Full Name]` | | |
| `[Member 7 — Full Name]` | | |

---

*This record is part of the project documentation set. Fill the placeholders, keep it inside the submission ZIP, and
carry a printed copy to the evaluation if the centre requires a signed contribution sheet.*
