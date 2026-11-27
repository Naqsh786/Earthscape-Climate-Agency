# Requirements Checklist: EarthScape Climate Agency

This checklist outlines all functional, non-functional, and academic submission requirements defined in `spec/Big Data-EarthScape_Climate_Agency.docx` and `spec/Readme-Student Guide-eProject Process.txt`. It is kept updated throughout implementation.

---

## 1. Functional Requirements

| # | Feature Area | Official Specification Details | Assigned Component / File | Status |
|---|---|---|---|:---:|
| **FR-01** | **User Authentication & Authorization** | Secure authentication with roles (Admin, Analyst); role-based access control (RBAC) on API & React routes; password hashing. | `backend/routes/auth.py`, `frontend/src/context/AuthContext.jsx` | [x] Ready for Phase 3/6 |
| **FR-02** | **Data Ingestion** | Support historical batch datasets (CSV/JSON) and real-time streaming ingestion from weather sensors and satellites. | `data/generate_dataset.py`, `scripts/live_feed.py` | [x] Completed (Phase 1) |
| **FR-03** | **Data Storage** | Scalable storage using HDFS partitioning strategy (`year=YYYY/region=REGION/`) and MongoDB indexed collections. | `hadoop/hdfs_storage/`, `backend/db.py` | [x] Completed (Phase 2 & 3) |
| **FR-04** | **Batch Processing** | Hadoop MapReduce jobs (Python streaming) for parallel aggregation (averages, patterns, anomalies) with missing value handling. | `hadoop/mapper.py`, `hadoop/reducer.py`, `hadoop/run_mapreduce.py` | [x] Completed (Phase 2) |
| **FR-05** | **Real-time Processing** | Continuous sensor streaming merged with batch results; dashboard displays auto-refreshing live telemetry via API polling. | `scripts/live_feed.py`, `backend/routes/climate.py` | [x] Completed (Phase 5) |
| **FR-06** | **Machine Learning Models** | Predictive analysis of trends (Linear Regression), anomaly detection (Isolation Forest / z-score), correlation analysis, model re-training. | `ml/train_models.py`, `ml/forecast.py`, `ml/anomalies.py` | [x] Completed (Phase 4) |
| **FR-07** | **Data Visualization** | Interactive web dashboard with multi-metric filters (Year, Region), temperature trend charts, prediction curves, and OpenStreetMap. | `frontend/src/pages/Dashboard.jsx`, `MLInsights.jsx` | [x] Completed (Phase 7) |
| **FR-08** | **Notifications & Alerts** | Automated alerts based on configurable thresholds (e.g. max temperature); dynamic Admin settings UI modifying alerts without code change. | `pipeline/alert_engine.py`, `frontend/src/pages/Alerts.jsx` | [x] Completed (Phase 5 & 7) |
| **FR-09** | **Feedback & Support** | Support desk system enabling users to submit inquiries; Admin panel to review, filter, and update ticket statuses. | `backend/routes/feedback.py`, `frontend/src/pages/Feedback.jsx`, `frontend/src/pages/AdminFeedback.jsx` | [x] Completed (Phase 6 & 7) |

---

## 2. Non-Functional Requirements

| # | Quality Attribute | Official Specification Details | Implementation Strategy | Status |
|---|---|---|---|:---:|
| **NFR-01** | **Performance & Monitoring** | Track data processing durations and execution times; display system logs. | `job_logs` collection in MongoDB + `backend/routes/performance.py` | [x] Initialized (Phase 2/3) |
| **NFR-02** | **Data Security** | Passwords hashed via scrypt (Werkzeug 3.0 default); JWT tokens for session auth; environment variables in `.env`; zero credentials hardcoded. | `backend/routes/auth.py`, `.env.example`, `.gitignore` | [x] Built (Phase 0 & 3) |
| **NFR-03** | **Reliability & Backup** | High reliability design; automated database backup script exporting collections to JSON / mongodump. | `scripts/backup_mongodb.py`, `scripts/restore_mongodb.py` | [x] Built (Phase 3) |
| **NFR-04** | **Scalability** | Horizontal scalability principles; HDFS data partitioning (`year/region`); MongoDB compound indexing & TTL self-cleaning. | `docs/developer_guide.md`, `backend/db.py` TTL indexes | [x] Built (Phase 2 & 3) |
| **NFR-05** | **Standards & Compliance** | Adherence to climate science metrics (WMO standards: Celsius, mm rainfall, ppm CO2). | `docs/assumptions.md` | [x] Built (Phase 0) |

---

## 3. Academic Deliverables & Submission Rules

| Deliverable | Description | Aptech Spec Source | Target Location | Status |
|---|---|---|---|:---:|
| **Status Report 1** | First progress report detailing completed ingestion, Hadoop & database setup. | `eProject_Status_Report(V1).xls` | `docs/status_report_1.md` | [x] Draft completed (Phase 9) — student fills name/enrolment/dates |
| **Status Report 2** | Final progress report detailing UI, ML, alerts, and evaluation readiness. | `eProject_Status_Report(V1).xls` | `docs/status_report_2.md` | [x] Draft completed (Phase 9) — student fills name/enrolment/dates |
| **Feedback Form** | Filled draft of student feedback on project scope and mentor guidance. | `eProject_Feeback_Form.xls` | `docs/feedback_form_draft.md` | [x] Draft completed (Phase 9) — student fills personal details |
| **Project Report** | Problem definition, architecture, design specifications, test data, setup instructions. | Final Project Report Guidelines | `docs/project_report.md` | [x] Completed (Phase 9) |
| **Diagrams** | Context DFD (Level 0), Level 1 DFD, and System Flowcharts. | Project Deliverables Requirement | `docs/diagrams.md` (§1 Level 0, §2 Level 1, §3 flowchart — each with Mermaid source + explanation) | [x] Completed (Phase 9) |
| **User & Dev Guides** | User handbook with 10 FAQs and comprehensive Developer reference. | User & Developer Documentation | `docs/user_guide.md`, `docs/developer_guide.md` | [x] Completed (Phase 9) |
| **Video Script** | 3-5 minute demonstration script for recording the project presentation. | Spec Deliverables Requirement | `docs/video_demonstration_script.md` | [x] Completed (Phase 9) — student records the video |
| **Credentials File** | Login details for Admin, Analyst, and read-only MongoDB evaluator user. | Submission Guidelines | `docs/credentials.md` | [x] Completed (Phase 9) |
| **Final ZIP Archive** | Single compressed ZIP formatted strictly as `BATCH_GROUP_ProjectTitle`. | Process Rules (Only 1 submission allowed) | `scripts/make_zip.py` | [x] Built (Phase 10) — pass the real batch/group with `--prefix` |
| **Team Contribution Record** | Module ownership for all group members. | Centre requirement for group eProjects | `docs/team_roles_and_contribution.md` | [x] Completed (names pending) |

---

## 4. Specification Deviations & Known Limitations

Every item below is a deliberate, disclosed deviation from the specification text — not an undiscovered gap. The evaluator should read this table together with `docs/assumptions.md`.

| Spec Requirement | What Is Delivered | Why / Where Disclosed |
|---|---|---|
| **Data Ingestion:** satellite imagery, weather station records, environmental sensor data | Synthetic dataset covering the same schema (`date, region, temperature, rainfall, co2`), generated with realistic baselines, missing values and injected outliers; live sensor simulator for the real-time channel | No licensed satellite feed available; pipeline is format-agnostic and runs unchanged on a real CSV. `docs/assumptions.md` §4 |
| **Data Storage / Processing:** Apache Hadoop, HDFS, MapReduce cluster | Hadoop Streaming `mapper.py` / `reducer.py` executed through a local streaming runner plus HDFS-style `year=/region=` partitioning (25 partitions); a real-cluster submission script is included | Multi-node Hadoop is impractical on a single Windows laptop; scripts honor the stdin/stdout contract and deploy unchanged. `docs/assumptions.md` §3, `hadoop/submit_hadoop_cluster.sh` |
| **Query engine / BI:** Impala, Tableau | MongoDB aggregation pipelines (`$match/$group/$avg/$min/$max`) and a React 19 + Recharts + Leaflet dashboard | Paid/proprietary tooling; free equivalents deliver the same analytics with role-based UI. `docs/assumptions.md` §1–§2 |
| **Notifications & Alerts:** automated notifications to stakeholders in real time | Threshold rules re-evaluated on every settings change, alerts persisted with ACTIVE/ACKNOWLEDGED status, in-app alert screen, 5-second live telemetry polling | No mail/SMS gateway exists on a free tier and the spec does not name a channel. Email/push delivery is the documented extension point. `docs/developer_guide.md` §7 |
| **Performance Monitoring:** system performance, resource utilization, processing times | `job_logs` records every pipeline stage and ML job with start time, duration, record counts and status, exposed to Admin at `/api/performance/logs` | Processing times and throughput are measured directly; host CPU/RAM telemetry is out of scope for a single-machine deployment. `docs/project_report.md` §7 |
| **Data Security:** encryption during storage and transmission | scrypt password hashing, signed JWT with tamper detection, RBAC on every mutation, TLS to Atlas, no secrets in source, clean 503 without leaking connection details | Passwords and transport are protected; field-level encryption at rest is not implemented, and the optional local-MongoDB demo mode runs unencrypted on loopback only. `docs/assumptions.md` §6 |
| **Reliability:** 99% uptime | Single-instance deployment, automated JSON backup/restore verified across 11 collections, graceful degradation (clean HTTP 503) when the database is unreachable | Uptime SLA and failover require managed multi-node hosting; measured reliability behavior and the recovery drill are documented instead. `docs/test_cases_and_results.md` TC-22, TC-23 |
| **Scalability:** horizontal scaling and load balancing | HDFS-style partitioning, compound indexes, TTL-bounded live collection, stateless JWT API that can be replicated behind a load balancer | Horizontal scaling is an architectural property, not something demonstrable on one laptop; the design and constraints are documented. `docs/developer_guide.md` §6 |
| **Deliverable:** video of the application working | Scripted 3–5 minute walkthrough with step-by-step shots, narration and timings | Recording is performed by the group on the demo machine: `docs/video_demonstration_script.md` |

