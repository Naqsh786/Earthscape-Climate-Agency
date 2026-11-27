# EarthScape Climate Agency - Test Cases & Verification Results

This document records the formal quality assurance, automated test results, boundary verifications, and manual browser testing checklist for the **EarthScape Climate Agency** eProject across all 9 specification modules.

---

## 1. Automated Integration & Functional Test Results

| Test ID | Module | Feature Under Test | Test Steps | Expected Result | Actual Result | Evidence | Status |
|:---:|:---|:---|:---|:---|:---|:---|:---:|
| **TC-01** | 5.2 Ingestion | Missing Data Imputation | Run `pipeline/clean_data.py` on raw climate CSV with deliberate nulls. | Imputes nulls using regional-monthly median baselines; outputs clean CSV without dropping rows. | Imputed Temp=144, Rain=97, CO2=75. Output matches 9,130 records. | `scripts/clean_data.py` output | **PASS (automated)** |
| **TC-02** | 5.4 Batch processing | Simulated MapReduce Aggregations | Execute `hadoop/run_mapreduce.py` streaming data through `mapper.py` and `reducer.py`. | Generates 300 monthly aggregates (5 regions × 60 months) with avg/min/max temperature, total rain, and avg CO2. | Produced 300 rows in `data/aggregates.csv` in 0.12s. | `hadoop/run_mapreduce.py` output | **PASS (automated)** |
| **TC-03** | 5.4 Batch processing | HDFS Directory Partitioning | Run `hadoop/partition_hdfs.py`. | Organizes clean data into 25 partitions formatted as `year=YYYY/region=REGION/data.csv`. | 25 partition folders created with 9,130 partitioned records. | `hadoop/partition_hdfs.py` output | **PASS (automated)** |
| **TC-04** | 5.3 Storage | Atlas Indexes & TTL Protection | Execute `backend/init_db.py`. | Creates compound index on `(region, date)` and 2-hour TTL index on `live_readings`. | Compound and TTL indexes created and active in Atlas M0. | `backend/init_db.py` output | **PASS (automated)** |
| **TC-05** | 5.3 Storage | Idempotent Atlas Seeding | Run `backend/init_db.py` multiple times consecutively. | Detects existing records; skips duplicate inserts; confirms counts. | Verified: 9,130 readings, 300 aggregates, 2 demo users preserved without duplicates. | `backend/init_db.py` re-run | **PASS (automated)** |
| **TC-06** | 5.6 ML | Linear Regression Trend Forecast | Execute `ml/forecast.py`. | Produces 365-day forward forecast per region (3,650 records total) with sinusoidal seasonal decomposition. | Generated 3,650 forecast predictions in `predictions` collection. | `ml/forecast.py` output | **PASS (automated)** |
| **TC-07** | 5.6 ML | Isolation Forest Anomaly Detection | Execute `ml/anomalies.py`. | Detects deliberate heatwave/flood outliers using Isolation Forest (contamination=0.02) and Z-score \|z\| ≥ 2.5. | Identified 189 severe anomalies classified as CRITICAL, HIGH, MODERATE. | `ml/anomalies.py` output | **PASS (automated)** |
| **TC-08** | 5.6 ML | Pearson Correlation Matrix | Execute `ml/correlations.py`. | Calculates Pearson $r$ across pairs. Verified on synthetic dataset: weak-to-moderate positive $r \approx +0.31$. | Generated 8 correlation records stored in `correlations` collection. | `ml/correlations.py` output | **PASS (automated)** |
| **TC-09** | 5.8 Alerts | Dynamic Threshold Sensitivity | API test: set temperature_max to 40 (lower) and record alert total; set to 45 (higher) and record; assert count(40) > count(45); restore 42. | Saving threshold re-runs alert engine; alert total increases as the threshold is tightened. | Verified: 241 alerts at 40 °C, 130 alerts at 45 °C, restored to 149 at 42 °C (`count(40) > count(45)` holds). | `scripts/test_api.py` + alert engine re-evaluation | **PASS (automated)** |
| **TC-10** | 5.5 Real-time | Real-Time Telemetry Stream | Run `scripts/live_feed.py --test`. | Generates IoT telemetry; inserts into Atlas `live_readings` every 3.5s with random heat surge spikes. | 3 test readings streamed and committed to Atlas with TTL expiry. | `scripts/live_feed.py --test` | **PASS (automated)** |
| **TC-11** | 5.1 Authentication | Public Signup Role Enforcement | `POST /api/auth/signup` with valid payload. | Always assigns `Analyst` role. Public signup cannot create `Admin`. | Account created with role `Analyst` and valid JWT token. | `scripts/test_api.py` | **PASS (automated)** |
| **TC-12** | 5.1 Authentication | Duplicate Account Registration | `POST /api/auth/signup` with existing username or email. | Rejects with HTTP 409 Conflict. | Returned HTTP 409: "Username or email already registered". | `scripts/test_api.py` | **PASS (automated)** |
| **TC-13** | 5.1 Authentication | Password Hashing Verification | Inspect database user document after signup. | Password stored as cryptographic `scrypt` hash; plaintext password never stored. | Verified `scrypt:32768:8:1$...` hash stored in `users.password_hash`; no plaintext field exists in the document. | Direct DB inspection of `users` collection | **PASS (automated)** |
| **TC-14** | 5.1 Authentication | Tampered JWT Signature | Request protected route with modified JWT signature string. | Rejects with HTTP 401 Unauthorized. | Returned HTTP 401: "Invalid token". | `scripts/test_api.py` | **PASS (automated)** |
| **TC-15** | 5.1 Authentication | Role Guard on Admin Route | Analyst JWT calls `POST /api/auth/create-admin` or `POST /api/ml/retrain`. | Rejects with HTTP 403 Forbidden. | Returned HTTP 403: "Admin access required". | `scripts/test_api.py` | **PASS (automated)** |
| **TC-16** | Non-functional | Hard-Cap Pagination Limit | `GET /api/climate/data?limit=9999`. | Clamps `limit` to maximum 500 records to protect memory and network payload. | Returned maximum 500 records with `limit: 500`. | `scripts/test_api.py` | **PASS (automated)** |
| **TC-17** | Non-functional | Production Vite Build | Run `npm run build` inside `frontend/`. | Compiles all JSX, CSS, and assets with lazy chunking and zero errors. | Build completes with zero errors. | `npm run build` output | **PASS (automated)** |
| **TC-18** | Non-functional | Leaflet OpenStreetMap Markers | Load Dashboard page with map markers. | Renders 5 regional station markers with custom popups (Vite icon asset fix applied). | Map renders OSM tiles, 5 regional markers and popups; Leaflet marker icons load from `node_modules/leaflet/dist/images/`. | Live browser verification of Dashboard | **PASS (verified in browser)** |
| **TC-19** | 5.9 Feedback | Feedback Input Length Limits | `POST /api/feedback/` with subject > 200 chars or message > 2000 chars. | Rejects with HTTP 422 Unprocessable Entity. | Returned HTTP 422 with validation error details. | `scripts/test_api.py` | **PASS (automated)** |
| **TC-20** | 5.9 Feedback | Admin Status Transition | Admin calls `PUT /api/feedback/<id>/status` with `RESOLVED`. | Updates ticket status; rejects invalid states like `INVALID_STATE`. | Successfully updated to RESOLVED; invalid status returned 422. | `scripts/test_api.py` | **PASS (automated)** |
| **TC-21** | Non-functional | Big Data Job Execution Logging | Run `scripts/run_pipeline.py`. | Records execution time, duration, and status of all 7 pipeline stages into Atlas `job_logs`. | 7 stages logged and viewable by Admin at `/api/performance/logs`. | `scripts/run_pipeline.py` output | **PASS (automated)** |
| **TC-22** | Non-functional | Database Outage Error Handling | Call API with unreachable `MONGO_URI`. | Gracefully returns clean HTTP 503 JSON without crashing or leaking credentials. | Returned HTTP 503: "Database service unavailable". Zero leak. | `scripts/test_api.py` + `backend/app.py` | **PASS (automated)** |
| **TC-23** | Non-functional | Full Backup & Restore Portability | Run `scripts/test_backup_restore.py`. | Exports JSON dump; restores to test database; document counts match 100%. | Document counts match the exported `backup_manifest.json` for all 11 collections. | `scripts/test_backup_restore.py` | **PASS (automated)** |

---

## 2. Manual Browser Testing Checklist

**Tested by:** [student name] | **Date:** [DD/MMM/YYYY] | **Browser:** [browser]

Use this checklist during your personal evaluation or teacher demonstration:

### A. Authentication & Role Separation
**Result / notes:** 
- [ ] **1. Login as Analyst:**
  - Navigate to `http://localhost:5173/login`.
  - Enter `analyst` / `Analyst@123`.
  - Click **Sign In**.
  - Verify redirect to `/dashboard`.
  - In top-right navbar, verify badge: `Analyst: analyst`.
  - Confirm Admin links (`Admin Feedback`, `Logs`) are **hidden** from navbar.
- [ ] **2. Analyst Role Guard Test:**
  - Manually type `http://localhost:5173/performance` into the browser URL bar.
  - Verify you are immediately redirected back to `/dashboard`.
- [ ] **3. Logout & Switch to Admin:**
  - Click **Logout**.
  - Enter `admin` / `Admin@123`.
  - Click **Sign In**.
  - Verify navbar shows: `Admin: admin`, and both `Admin Feedback` and `Logs` links appear.

### B. Climate Dashboard
**Result / notes:**
- [ ] **4. KPI Metric Cards:**
  - Verify Average Temperature, Rainfall, CO2, and Active Alerts display calculated numeric values.
- [ ] **5. Dynamic Filter Controls:**
  - Change **Region** dropdown from "All Regions" to "Punjab".
  - Verify charts and KPI cards update specifically for Punjab.
  - Confirm the monthly trend charts span the full 2021–2025 record (the Dashboard filter is region-only).
- [ ] **6. Interactive Map:**
  - Scroll down to the **Regional Weather Stations** map.
  - Click on a marker (e.g. Gilgit-Baltistan or Sindh).
  - Verify the popup displays station temperature, rainfall, and CO2 readings.
- [ ] **7. Live Sensor Telemetry Stream:**
  - Look at the **Real-Time Sensor Telemetry** panel.
  - Verify the green pulse indicator glows.
  - Watch the table update every 5 seconds as new readings are polled from MongoDB.

### C. Machine Learning Insights
**Result / notes:**
- [ ] **8. ML Forecast Visualizer:**
  - Click **ML Insights** in the navbar.
  - Select a target region (e.g., "Khyber Pakhtunkhwa").
  - Verify the 365-day forward forecast line chart renders predicted seasonal temperature and rainfall curves.
- [ ] **9. Anomaly Detection Table:**
  - Inspect the detected anomalies table.
  - Filter by **Severity** (select "Critical Only", value `CRITICAL`).
  - Test pagination buttons (**Next →**, **← Previous**).
- [ ] **10. Correlation Matrix:**
  - Scroll to the Pearson correlation table.
  - Verify positive correlation badges are green (`+0.3134`) and negative regional correlations are highlighted.
- [ ] **11. Admin Model Retraining:**
  - Click **🔄 Retrain ML Models (Admin)**.
  - Accept confirmation prompt.
  - Verify button shows "⏳ Retraining Models..." with spinner.
  - Verify green success notification appears once complete.

### D. Alerts & Dynamic Threshold Management
**Result / notes:**
- [ ] **12. Dynamic Threshold Editing:**
  - Click **Alerts** in navbar.
  - Under **Environmental Threshold Rules**, change `TEMPERATURE MAX` from `42.0` to `40.0`.
  - Click **Save**.
  - Verify green alert message: `Saved. 241 alerts match the new threshold.`
  - Verify the alert table refreshes and the number of triggered alerts immediately increases.
  - Restore the threshold back to `42.0` and click **Save**.
- [ ] **13. Alert Acknowledgment:**
  - Find an alert with status `ACTIVE`.
  - Click the **Acknowledge** button in the Action column.
  - Verify status changes to `ACKNOWLEDGED`.
  - **Important**: Saving any threshold change re-runs `evaluate_alerts()`, which deletes all alerts and recreates them with `status: "ACTIVE"`. An acknowledged alert becomes `ACTIVE` again after any threshold save triggers re-evaluation.

### E. Feedback & Support Desk
**Result / notes:**
- [ ] **14. User Feedback Submission:**
  - Click **Feedback** in navbar.
  - Choose category: `Data Discrepancy`.
  - Enter Subject: `Sensor calibration review`.
  - Enter Message: `Gilgit station sensor requires quarterly recalibration.`
  - Click **Submit Ticket**.
  - Verify green success banner with Ticket Reference ID.
- [ ] **15. Admin Feedback Queue:**
  - Click **Admin Feedback** in navbar.
  - Locate the newly created ticket.
  - Change status dropdown from `OPEN` to `IN_PROGRESS`.
  - Verify success message.
  - Change status to `RESOLVED` and verify status pill turns green.

### F. Performance Audit Logs
**Result / notes:**
- [ ] **16. Execution Audit Trail:**
  - Click **Logs** in navbar.
  - Verify table displays recorded pipeline jobs (`Pipeline_Stage_...`, `Database_Initialization_...`).
  - Verify execution duration seconds and `SUCCESS` status tags.

