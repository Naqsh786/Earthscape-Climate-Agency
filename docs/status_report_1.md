# Aptech eProject Status Report (1st Status Submission)
**Template Match:** `spec/eProject_Status_Report(V1).xls` -> Sheet: `eProject Status Report`

Copy and paste the exact text below directly into the corresponding cells of your Excel file:

---

### Table: Direct Excel Cell Mapping (1st Status)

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
| **1st Status Date** | Date in DD/MMM/YYYY format on which 1st status sent | [DD/MMM/YYYY] |
| **Snapshot Attached** | Select "Yes" if snapshot attached else "No" | [Yes/No] |
| **Description / Review Doc** | Select "Yes" if description doc attached else "No" | [Yes/No] |
| **Projects Status / Mentoring** | Current technical progress and milestones reached | Phase 0 to Phase 5 fully completed and verified in MongoDB Atlas. 1) Data Ingestion & Cleaning: 9,130 climate records covering Punjab, Sindh, KPK, Balochistan, Gilgit-Baltistan with missing values imputed using regional-monthly median baselines. 2) Hadoop MapReduce (local Hadoop Streaming simulation using mapper.py | sort | reducer.py): 25 HDFS-style partition folders generated; Python mapper and reducer executed in 0.126s generating 300 monthly aggregates. The mapper and reducer scripts follow the standard Hadoop Streaming stdin/stdout contract and can be deployed unchanged on a real Hadoop cluster. 3) MongoDB Atlas Layer: Indexes created (compound on region+date, 2-hour TTL index on live_readings to protect 512 MB M0 quota). Atlas seeded with 9,130 climate readings, 300 aggregates, 2 hashed demo users (admin, analyst), and 4 alert thresholds. Verified idempotency. 4) Machine Learning Engine: Trained Linear Regression forecasting (3,650 future daily predictions across 5 regions), Isolation Forest + Z-score anomaly detection (189 climate anomalies detected), and Pearson correlation matrix (8 pairs). All ML datasets stored in Atlas collections (predictions, anomalies, correlations) and execution logged to job_logs. 5) Real-Time Alerts & Telemetry: Built dynamic alert engine (tested threshold sensitivity: 130 alerts at 45°C vs 241 alerts at 40°C) and background live feed simulator emitting telemetry every 3.5s with automatic TTL expiration. |
| **Students comment** | Student reflections and work log | [Your text] |
| **How our suggestion helped you** | Impact of mentor guidance | [Your text] |
| **Feedback / Remarks** | General remarks and next steps | [Your text] |

---