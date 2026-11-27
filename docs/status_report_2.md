# Aptech eProject Status Report (2nd and Final Status Submission)
**Template Match:** `spec/eProject_Status_Report(V1).xls` → Sheet: `eProject Status Report`

Copy and paste the exact text below directly into the corresponding cells of your Excel file:

---

### Table: Direct Excel Cell Mapping (2nd and Final Status)

| Excel Row Label | Field Description | Value to Copy into Excel |
| :--- | :--- | :--- |
| **Name** | Enter your Name | *[Your Full Name]* |
| **Enrollment No.** | Enter your Enrollment Number | *[Your Enrollment No.]* |
| **Curriculum** | Enter your Curriculum | *[Your Curriculum]* |
| **Semester** | Enter the Semester for which the eProject is assigned | Semester 6 |
| **Centre Name** | Enter the Centre Name | *[Your Centre Name]* |
| **Eproject Title** | Enter the eProject Title which has been alloted to you | Big Data - EarthScape Climate Agency |
| **Duration of the projects** | Available in eProject Specification email | [Duration, e.g., 30 Days (4 Weeks)] |
| **Start Date (DD/MMM/YYYY)** | Available in eProject Specification email | [DD/MMM/YYYY] |
| **End Date (DD/MMM/YYYY)** | Available in eProject Specification email | [DD/MMM/YYYY] |
| **2nd & Final Status Sent Date (DD/MMM/YYYY)** | Date in DD/MMM/YYYY format on which Final status sent | [DD/MMM/YYYY] |
| **Snapshot** | Select "Yes" if snapshot attached else "No" | [Yes/No] |
| **Description / Review Document** | Select "Yes" if description doc attached else "No" | [Yes/No] |
| **Projects Status / Mentoring** | Final system implementation status & deliverable verification | System complete and tested. 1) Big data processing via local Hadoop Streaming simulation (mapper.py | sort | reducer.py) producing 300 monthly aggregates; scripts adhere to stdin/stdout contract and run unchanged on real cluster. 2) ML pipeline: 365-day Linear Regression forecasting (3,650 predictions), Isolation Forest (contamination=0.02) + Z-score (|z|≥2.5) detecting 189 anomalies, Pearson correlations (8 pairs, global CO2–Temperature r≈+0.3134 from synthetic data). 3) Alert engine with real-time sensor simulator (3.5s interval, 2-hour TTL auto-expiry in Atlas M0). 4) Flask REST API with JWT authentication, RBAC (Admin/Analyst), scrypt password hashing, PyMongo aggregation pipelines (52 automated API tests exist; 20 formal test cases pass automated / 3 pending manual pending DB connection). 5) React 19 + Vite dashboard with Recharts and Leaflet OpenStreetMap: Main Dashboard, ML Insights (Admin retrain), Alerts (dynamic thresholds), Feedback (user submit), Admin Feedback (triage OPEN/IN_PROGRESS/RESOLVED), Performance (job_logs). 6) Documentation: Level 0/1 DFDs, Flowcharts, 10 FAQs, Developer Guide, Video Script, universal JSON database backups. |
| **Students comment** | Student reflections and work log | [Your text] |
| **How our suggestion helped you** | Impact of mentor guidance | [Your text] |
| **Feedback / Remarks** | General remarks and final readiness | [Your text] |

---