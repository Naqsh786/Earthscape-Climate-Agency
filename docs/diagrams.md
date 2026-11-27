# EarthScape Climate Agency — System Diagrams

This one file holds all three diagrams required by the specification, each with its
Mermaid source (so it can be re-rendered) and a short explanation.

**How to view:** open this file in VS Code (Markdown Preview Mermaid Support extension),
GitHub, or paste a diagram block into <https://mermaid.live/>. Each block is a complete,
standalone diagram.

| Section | Diagram | Spec requirement |
|---|---|---|
| 1 | Context Diagram (DFD Level 0) | Design — Context DFD |
| 2 | DFD Level 1 (process decomposition) | Design — Level 1 DFD |
| 3 | System Flowchart (end-to-end execution) | Design — System Flowchart |

---

## 1. DFD Level 0 — Context Diagram

Shows the whole system as a single process (`0.0 EarthScape Big Data Climate System`)
and what crosses its boundary.

```mermaid
flowchart TD
    %% EarthScape Climate Agency - Context Level 0 DFD
    U1[("External Users:\nAdmin & Analyst")]
    S1[("Data Sources:\nWeather Stations, Satellites, IoT")]
    P0[["0.0\nEarthScape Big Data\nClimate System"]]
    DB[("Storage:\nMongoDB & HDFS")]

    S1 -->|Raw Weather & Climate Streams| P0
    U1 -->|Authentication & Threshold Config| P0
    P0 -->|Partitioned Data & Aggregates| DB
    DB -->|Historical & Live Telemetry| P0
    P0 -->|Dashboards, Trends, Alerts, Reports| U1
```

### External entities

| Entity | Description | Data flows |
|--------|-------------|------------|
| **External Users: Admin & Analyst** | Human stakeholders who authenticate and interact with the system | **Input:** authentication credentials, threshold configuration changes. **Output:** dashboards, trend charts, alerts, reports |
| **Data Sources: Weather Stations, Satellites, IoT** | Origin of raw climate telemetry (simulated in this project) | **Into system:** raw weather and climate streams (CSV, simulated real time) |
| **Storage: MongoDB & HDFS** | Persistent stores (inside the system in reality, drawn outside here for clarity) | **Bidirectional:** partitioned data and aggregates written; historical and live telemetry read |

### Data flows

1. **Raw streams → system:** synthetic dataset generation (`data/generate_dataset.py`) and the live sensor simulator (`scripts/live_feed.py`) feed temperature, rainfall and CO2 records.
2. **Auth & threshold config → system:** users log in (JWT); Admin users change alert thresholds in the UI.
3. **System → storage:** partitioned HDFS-style files (`hadoop/hdfs_storage/`) and MongoDB collections (11).
4. **Storage → system:** historical readings, monthly aggregates, ML predictions/anomalies, live readings, alert settings.
5. **System → users:** React dashboard (KPIs, Recharts, Leaflet map), ML insights, alert table, feedback status, performance logs.

### Key point

Storage is drawn as an external entity at this level to show the dependency on MongoDB
(cloud) and local HDFS-style partitioning. Level 1 breaks it into individual collections.

---

## 2. DFD Level 1 — Process Decomposition

Breaks the single context process into six processes and their data stores.

```mermaid
flowchart TD
    %% EarthScape Climate Agency - Level 1 DFD
    User[("Stakeholders / Users")]
    SensorStream[("Live Sensors & Ingestion Sources")]

    P1[["1.0\nUser Auth &\nAccess Control"]]
    P2[["2.0\nData Cleaning &\nHDFS Partitioning"]]
    P3[["3.0\nHadoop MapReduce\nBatch Processing"]]
    P4[["4.0\nMachine Learning\nEngine"]]
    P5[["5.0\nReal-time Alert\nEngine"]]
    P6[["6.0\nInteractive React\nDashboard API"]]

    D_Users[("D1: users")]
    D_Raw[("D2: HDFS Storage")]
    D_Clean[("D3: climate_readings")]
    D_Live[("D4: live_readings")]
    D_Agg[("D5: aggregates")]
    D_ML[("D6: predictions & anomalies")]
    D_Alerts[("D7: alerts & settings")]
    D_Feedback[("D8: feedback")]

    User -->|Login Credentials| P1
    P1 -->|Query & Validate| D_Users
    P1 -->|JWT Claims & Role| User

    SensorStream -->|Raw CSV Telemetry| P2
    P2 -->|Imputed Clean Records| D_Clean
    P2 -->|Partitioned Data| D_Raw

    D_Raw -->|Streaming Records| P3
    P3 -->|Batch Aggregates| D_Agg

    SensorStream -->|Continuous Readings| D_Live

    D_Clean -->|Historical Dataset| P4
    P4 -->|Forecasts & Anomalies| D_ML

    D_Live -->|Recent Readings| P5
    D_Alerts -->|Configured Limits| P5
    P5 -->|Triggered Alerts| D_Alerts

    User -->|View Dashboard / Apply Filters| P6
    D_Clean -->|Historical Data| P6
    D_Agg -->|Aggregated Trends| P6
    D_ML -->|Predictions| P6
    D_Alerts -->|Active Alerts| P6
    D_Live -->|Live Telemetry| P6
    P6 -->|Rendered Charts & Leaflet Map| User
```

### Processes

| ID | Name | What it does | Key files |
|----|------|--------------|-----------|
| **1.0** | User Auth & Access Control | JWT login, role checks (Admin/Analyst), signup, profile | `backend/routes/auth.py`, `backend/utils.py` |
| **2.0** | Data Cleaning & HDFS Partitioning | Missing-value imputation (regional-monthly median), HDFS-style partitioning by year/region | `pipeline/clean_data.py`, `hadoop/partition_hdfs.py` |
| **3.0** | Hadoop MapReduce Batch Processing | Streaming MapReduce (`mapper.py \| sort \| reducer.py`) producing 300 monthly aggregates | `hadoop/mapper.py`, `hadoop/reducer.py`, `hadoop/run_mapreduce.py` |
| **4.0** | Machine Learning Engine | Linear Regression forecasts (3,650), Isolation Forest + Z-score anomalies (189), Pearson correlations (8 pairs) | `ml/forecast.py`, `ml/anomalies.py`, `ml/correlations.py`, `ml/train_models.py` |
| **5.0** | Real-time Alert Engine | Compares readings against Admin-configurable thresholds | `pipeline/alert_engine.py`, `backend/routes/alerts.py` |
| **6.0** | Dashboard API | Flask REST endpoints serving climate data, aggregates, ML output, alerts, feedback, logs | `backend/app.py`, `backend/routes/*.py`, `frontend/src/` |

### Data stores

| ID | Name | Where it lives | Contents |
|----|------|----------------|----------|
| **D1** | users | MongoDB `users` | admin + analyst, scrypt hashes, roles |
| **D2** | HDFS storage | `hadoop/hdfs_storage/year=YYYY/region=REGION/` | 25 partitions, 9,130 clean records |
| **D3** | climate_readings | MongoDB `climate_readings` | 9,130 cleaned historical records |
| **D4** | live_readings | MongoDB `live_readings` (2-hour TTL) | recent sensor readings, auto-expired |
| **D5** | aggregates | MongoDB `aggregates` | 300 monthly aggregates |
| **D6** | predictions / anomalies / correlations | MongoDB | 3,650 forecasts, 189 anomalies, 8 pairs |
| **D7** | alerts / settings | MongoDB | 149 alerts, 4 threshold settings |
| **D8** | feedback | MongoDB | user support tickets |

### Data flows

1. **Users ↔ 1.0:** credentials in, JWT + role out, validated against D1.
2. **Stream → 2.0:** raw CSV → imputed records → D3, partitioned → D2.
3. **D2 → 3.0:** streaming records → monthly aggregates → D5.
4. **Stream → D4:** continuous inserts (≈3.5 s interval).
5. **D3 → 4.0:** historical data → forecasts, anomalies, correlations → D6.
6. **D4 + D7 → 5.0:** live readings vs thresholds → triggered alerts → D7.
7. **Users → 6.0:** filters → reads D3, D4, D5, D6, D7 → charts/map back to users.

### Key point

The batch path (2.0 → 3.0 → 4.0) and the real-time path (5.0, 6.0 reading D4) are kept
separate; the alert engine bridges both by checking thresholds against historical and live data.

---

## 3. System Flowchart — End-to-End Execution

The runtime order of the whole project, from ingestion to the user loop.

```mermaid
flowchart TD
    %% EarthScape Climate Agency - End-to-End System Flowchart
    Start([System Start]) --> Ingest[Generate / Ingest Climate Telemetry]
    Ingest --> Clean[Clean Data: Impute Missing Values & Parse Dates]
    Clean --> Partition[Partition Dataset into HDFS Layout: year/region]
    Partition --> MapReduce[Hadoop MapReduce Streaming: mapper.py | sort | reducer.py]
    MapReduce --> SaveAgg[Save Aggregates to data/aggregates.csv]
    SaveAgg --> MongoInit[Seed MongoDB: Collections, TTL Indexes, Demo Users]
    MongoInit --> LoadData[Load Clean Data & Aggregates into MongoDB]
    LoadData --> TrainML[Run ML Models: Linear Regression & Isolation Forest]
    TrainML --> AlertCheck[Evaluate Sensor Streams against Threshold Rules]
    AlertCheck --> API[Start Flask REST API with JWT Auth]
    API --> UI[Serve React Dashboard with Recharts & Leaflet Map]
    UI --> UserAction{User Action}
    UserAction -->|Filter Year / Region| API
    UserAction -->|Update Alert Threshold (Admin)| UpdateConfig[Update settings in MongoDB & config.json]
    UserAction -->|Submit Inquiry| SubmitFeedback[Store in feedback Collection]
    UserAction -->|Logout| End([Session Terminated])
```

### Steps

| Step | Node | Script / component |
|------|------|--------------------|
| 1 | Generate / ingest telemetry | `data/generate_dataset.py` |
| 2 | Clean: impute missing values, parse dates | `pipeline/clean_data.py` |
| 3 | Partition into HDFS layout | `hadoop/partition_hdfs.py` |
| 4 | Hadoop MapReduce streaming | `hadoop/run_mapreduce.py` |
| 5 | Save aggregates CSV | `data/aggregates.csv` |
| 6 | Seed MongoDB (collections, indexes, TTL, demo users) | `backend/init_db.py` |
| 7 | Load clean data and aggregates | `backend/init_db.py` (idempotent) |
| 8 | Run ML models | `ml/train_models.py` |
| 9 | Evaluate readings against thresholds | `pipeline/alert_engine.py` |
| 10 | Start Flask REST API (JWT) | `backend/app.py` |
| 11 | Serve React dashboard | `frontend/` (Vite 5173) |
| 12 | User action loop | `frontend/src/pages/*.jsx` |

### Decision points

- **User Action** branches to: filter, update threshold, submit inquiry, logout.
- **Admin-only paths:** threshold update, alert acknowledge, feedback triage, performance logs — all guarded by `@admin_required`.

### Key point

Steps 1–9 are linear and run once via `scripts/run_pipeline.py`. Steps 10–12 are cyclic:
the API and UI keep serving requests. The optional live feed simulator runs as a separate
process and feeds `live_readings` with a TTL.
