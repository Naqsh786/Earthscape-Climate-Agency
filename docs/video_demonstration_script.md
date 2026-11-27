# EarthScape Climate Agency — Video Demonstration Script

**Duration**: 3–5 minutes
**Format**: Screen recording with voiceover narration
**Resolution**: 1920×1080 (minimum 1280×720)
**Target Audience**: Aptech Evaluator / Teacher

---

## Pre-Recording Checklist

- [ ] Application running via `scripts\start_all.bat` (Flask on 5000, React on 5173)
- [ ] Live feed simulator running in separate terminal (`scripts\live_feed.py`)
- [ ] Browser: Chrome or Edge, zoom 100%, bookmarks bar hidden
- [ ] Demo credentials visible on login page (`VITE_SHOW_DEMO_LOGIN=true` in `frontend/.env`)
- [ ] Screen recorder ready (OBS, Windows Game Bar, or similar)
- [ ] Microphone tested, no background noise
- [ ] Have this script printed or on second monitor

---

## Scene-by-Scene Script

### Scene 1: Introduction (0:00–0:30) — 30 seconds
**Visual**: Title slide or terminal showing project folder
**Narration**:
> "This is EarthScape Climate Agency — a full-stack big data climate monitoring platform built for Aptech Semester 6 eProject. The entire stack is 100% free and open source: Python, React, MongoDB Atlas free tier, zero Docker, zero paid APIs. I'll demonstrate the complete workflow from login through dashboard, machine learning insights, dynamic alerts, feedback system, and performance audit logs."

**Actions**:
- Show project folder in Explorer (`<project folder>`)
- Briefly show `scripts\start_all.bat` running
- Cut to browser at `http://localhost:5173/login`

---

### Scene 2: Login & Role Separation (0:30–1:15) — 45 seconds
**Visual**: Login page with demo credentials box visible
**Narration**:
> "The application uses JWT authentication with role-based access control. Two demo accounts are provided: Analyst (read-only) and Admin (full access). Passwords are hashed with scrypt — the memory-hard default in Werkzeug 3.0."

**Actions**:
1. **Analyst Login** (0:35):
   - Enter `analyst` / `Analyst@123`
   - Click **Sign In**
   - Verify redirect to `/dashboard`
   - Point out top-right navbar: badge shows `Analyst: analyst`
   - Confirm **Admin Feedback** and **Logs** links are **hidden**

2. **Analyst Role Guard** (0:55):
   - Type `http://localhost:5173/performance` in address bar
   - Show immediate redirect back to `/dashboard`

3. **Switch to Admin** (1:00):
   - Click **Logout**
   - Enter `admin` / `Admin@123`
   - Click **Sign In**
   - Verify navbar shows `Admin: admin` with **Admin Feedback** and **Logs** links visible

---

### Scene 3: Main Dashboard Walkthrough (1:15–2:15) — 60 seconds
**Visual**: Dashboard page with all components visible
**Narration**:
> "The main dashboard provides a real-time operational view. KPI cards show aggregate metrics. Charts are powered by Recharts. The map uses Leaflet with OpenStreetMap — completely free. Live telemetry polls every 5 seconds from MongoDB Atlas."

**Actions**:
1. **KPI Metric Cards** (1:20):
   - Point out: Average Temperature, Rainfall, CO2, Active Alerts
   - Note values update with filters

2. **Dynamic Filter Controls** (1:30):
   - Change **Region** dropdown: "All Regions" → "Punjab"
   - Observe charts and KPIs update for Punjab only
   - Change **Year** dropdown to "2023"
   - Show monthly trendline updates

3. **Interactive Map** (1:45):
   - Scroll to **Regional Weather Stations** map
   - Click marker for **Gilgit-Baltistan**
   - Show popup with temperature, rainfall, CO2
   - Click **Sindh** marker

4. **Live Sensor Telemetry** (2:00):
   - Locate **Real-Time Sensor Telemetry** panel (bottom)
   - Point out green pulse indicator
   - Watch table update — new row every ~5 seconds
   - Mention: data from `live_readings` collection with 2-hour TTL auto-expiry

---

### Scene 4: ML Insights (2:15–3:00) — 45 seconds
**Visual**: ML Insights page (`/ml`, or click **ML Insights** in the navbar)
**Narration**:
> "The ML Insights page surfaces three machine learning outputs: 365-day forecasting with seasonal curves, anomaly detection combining Isolation Forest with statistical Z-scores, and Pearson correlation analysis. All models are retrainable by Admin."

**Actions**:
1. **Forecast Visualizer** (2:20):
   - Select region: "Khyber Pakhtunkhwa"
   - Show 365-day forward forecast line chart (temperature + rainfall curves)
   - Note seasonal sinusoidal pattern from Linear Regression

2. **Anomaly Detection Table** (2:35):
   - Scroll to anomalies table
   - Filter **Severity** → "Critical Only" (value `CRITICAL`)
   - Click **Next →** pagination, then **← Previous**

3. **Correlation Matrix** (2:45):
   - Scroll to Pearson correlation table
   - Highlight global CO2–Temperature: **+0.3134** (green badge = positive)
   - Note: weak-to-moderate, synthetic data disclaimer

4. **Admin Model Retraining** (2:55):
   - Click **🔄 Retrain ML Models (Admin)**
   - Accept confirmation prompt
   - Show spinner "⏳ Retraining Models..."
   - Wait for green success notification

---

### Scene 5: Alerts & Dynamic Thresholds (3:00–3:30) — 30 seconds
**Visual**: Alerts page (`/alerts`)
**Narration**:
> "Alerts are driven by four dynamic thresholds stored in MongoDB. Admins can modify thresholds in real-time. Saving a threshold triggers alert re-evaluation (takes ~2 seconds) and displays the updated alert count."

**Actions**:
1. **Threshold Editor** (3:05):
   - Under **Environmental Threshold Rules**, find `TEMPERATURE MAX`
   - Change `42.0` → `40.0`
   - Click **Save** (button disabled during evaluation, takes ~2 seconds)
   - Show green alert: `Saved. N alerts match the new threshold`
   - Observe alert table refresh — count updates after ~2 seconds (149 → ~241)
   - Restore to `42.0` and **Save**

2. **Alert Acknowledgment** (3:20):
   - Find an alert with status `ACTIVE`
   - Click **Acknowledge** in Action column
   - Verify status changes to `ACKNOWLEDGED`

---

### Scene 6: Feedback Flow (3:30–4:00) — 30 seconds
**Visual**: Feedback page (`/feedback`) → Admin Feedback (`/admin-feedback`)
**Narration**:
> "Analysts submit support tickets. Admins triage them through a three-state workflow: OPEN → IN_PROGRESS → RESOLVED."

**Actions**:
1. **Analyst Submit** (3:35):
   - Click **Feedback** in navbar (as Admin, but works for Analyst too)
   - Category: `Data Discrepancy`
   - Subject: `Sensor calibration review`
   - Message: `Gilgit station sensor requires quarterly recalibration.`
   - Click **Submit Ticket**
   - Show green success banner with Ticket Reference ID

2. **Admin Triage** (3:50):
   - Click **Admin Feedback** in navbar
   - Locate new ticket
   - Change status: `OPEN` → `IN_PROGRESS` → `RESOLVED`
   - Verify status pill turns green

---

### Scene 7: Performance Audit Logs (4:00–4:20) — 20 seconds
**Visual**: Logs page (`/performance`)
**Narration**:
> "Every pipeline stage execution is logged to MongoDB with duration and status. This provides an audit trail for performance monitoring and debugging."

**Actions**:
- Click **Logs** in navbar
- Show table: Job names (`Pipeline_Stage_1_Data_Generation...`), Duration (seconds), Status (`SUCCESS`)
- Mention: 7 stages, ~26 seconds total

---

### Scene 8: Backup/Restore Verification (4:20–4:40) — 20 seconds
**Visual**: Terminal running `test_backup_restore.py`
**Narration**:
> "Disaster recovery is verified by exporting all collections to JSON, restoring to a temporary database, and comparing document counts — 100% match."

**Actions**:
- Run: `.\.venv\Scripts\python scripts\test_backup_restore.py`
- Show output: "100% PASS (All counts match)"
- Mention: temp DB dropped automatically to protect Atlas quota

---

### Scene 9: Architecture Diagrams (4:40–5:00) — 20 seconds
**Visual**: Mermaid diagrams rendered in Markdown viewer (or GitHub/GitLab)
**Narration**:
> "The system architecture is documented with three diagrams: Context-level DFD (Level 0), Process-level DFD (Level 1), and End-to-End System Flowchart."

**Actions**:
- Open `docs/diagrams.md` in a Mermaid-capable viewer → show the context diagram (§1), the 6 processes / 8 data stores (§2) and the 12-step pipeline + user action loop (§3)

---

### Scene 10: Close (5:00–5:15) — 15 seconds
**Visual**: File Explorer showing submission folder / ZIP
**Narration**:
> "The complete submission includes source code, all documentation, database backups, and credentials. The project meets all Aptech functional and non-functional requirements. Thank you for your evaluation."

**Actions**:
- Show `BATCH_GROUP_BigData_EarthScape_Climate_Agency.zip` (or folder contents)
- Point out: `docs/credentials.md`, `backup/json_dump/`, `README.md`
- End recording

---

## Recording Tips

| Tip | Detail |
|-----|--------|
| **Pacing** | Speak clearly, ~150 words/minute. Pause 1 second after each action. |
| **Cursor** | Enable "show cursor clicks" in recorder. Move mouse deliberately. |
| **Text Readability** | Zoom browser to 110% if text is small. |
| **Mistakes** | If you stumble, pause 3 seconds, redo the sentence. Edit out later. |
| **Audio** | Record in a quiet room. Normalize audio in post (-3dB peak). |
| **Length** | Target 4:30 ± 30 seconds. Trim dead air in post. |

---

## Post-Production Checklist

- [ ] Trim to 3–5 minutes
- [ ] Add captions for key values (thresholds, counts, correlation)
- [ ] Blur any accidental `.env` or credential exposure (should not occur)
- [ ] Export as MP4 (H.264, 1080p, 30fps)
- [ ] Verify file size < 500 MB for submission
- [ ] Name file: `BATCH_GROUP_EarthScape_Demo.mp4`

---

*End of Video Demonstration Script*