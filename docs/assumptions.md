# EarthScape Climate Agency - Architectural Assumptions & Free Tooling Replacements

As required by Aptech Semester 6 eProject guidelines, all proprietary, paid, or incompatible technologies mentioned in the conceptual project specification have been substituted with **100% free, lightweight, and open-source equivalents**. This document records every architectural assumption made for development, testing, and evaluation.

---

### 1. Database & Query Engine: Impala / Hive → MongoDB Aggregation Pipeline
- **Specification Reference**: Apache Impala server / Hive SQL engine.
- **Replacement**: **MongoDB Community Edition & MongoDB Atlas (Free M0 Cluster)** with **PyMongo Aggregation Pipelines**.
- **Technical Justification**:
  - The project follows a strict **No-SQL** architectural standard. SQL databases (MySQL, Postgres, Hive, Impala) are eliminated.
  - MongoDB Aggregation Pipelines (`$match`, `$group`, `$sort`, `$project`, `$avg`, `$min`, `$max`) perform all multi-region analytical summarizations, grouping, and filtering natively in Python.
  - MongoDB Atlas provides a cloud-hosted, zero-installation setup with TLS encryption. It runs seamlessly on Windows and macOS without consuming local RAM.

### 2. Frontend & Visualization: Tableau → React 19 + Recharts + Leaflet
- **Specification Reference**: Tableau Desktop / Server.
- **Replacement**: Custom **React 19 (Vite)** single-page application using **Recharts** and **Leaflet (OpenStreetMap)**.
- **Technical Justification**:
  - Tableau Desktop is proprietary paid commercial software requiring an active license or temporary trial that expires.
  - A modern React dashboard provides a fully interactive, mobile-responsive web portal accessible by stakeholders via any standard browser.
  - Role-based routing protects administrative configuration views from analyst read-only views, which cannot be natively achieved in a standalone Tableau workbook without expensive server infrastructure.

### 3. Big Data Processing: Local Hadoop Streaming Simulation
- **Specification Reference**: Apache Hadoop, HDFS, and MapReduce cluster.
- **Delivered Implementation**:
  - The big data processing component runs as a **local Hadoop Streaming simulation** (`python mapper.py | sort | python reducer.py`). This is the delivered implementation, not a placeholder.
  - The mapper (`hadoop/mapper.py`) and reducer (`hadoop/reducer.py`) scripts strictly adhere to the standard Apache Hadoop Streaming standard (`sys.stdin` and `sys.stdout`), including the explicit shuffle-and-sort step between them.
  - Data is organized into an HDFS-style partitioned directory structure (`hadoop/hdfs_storage/year=YYYY/region=REGION/data.csv`, 25 partitions, 9,130 records), and `hadoop/submit_hadoop_cluster.sh` records the exact Streaming submission command.
  - **Scope decision (final):** a real multi-node Hadoop / WSL2 cluster was **not** installed for this submission. After review with the mentor, the running single-machine simulation was accepted as the implementation, so **no HDFS, YARN or MapReduce-cluster results are claimed anywhere in this project**.
  - The same two scripts can be deployed unchanged on a real cluster later via `hadoop jar hadoop-streaming.jar`; that remains future work (`docs/project_report.md` §10), not a completed result.

### 4. Climate Dataset: Synthetic Generation & Academic Honesty
- **Specification Reference**: Multi-source satellite imagery, weather station records, and environmental sensor readings.
- **Dataset Origin & Justification**:
  - The dataset (`data/raw_climate.csv`, 9,130 records across 5 regions from 2021 to 2025) is **100% synthetic**.
  - Synthetic data was deliberately generated because of the tight academic eProject timeline and to ensure full control over data quality and edge-case testing. Generating synthetic data allowed us to intentionally inject known missing values (144 temp, 97 rain, 75 CO2) and deliberate heatwave/flood outliers to thoroughly test the data cleaning and anomaly detection pipelines.
  - The synthetic generator models realistic regional climate baselines, seasonal sinusoidal temperature curves, and monsoon rainfall distributions.
  - **Portability**: The entire data wrangling, MapReduce, ML, and visualization pipeline is completely agnostic to data origin; it will run unchanged on any real climate CSV that adheres to the standard contract columns: `date`, `region`, `temperature`, `rainfall`, `co2`.

### 5. Statistical Correlation Clarification
- The calculated Pearson correlation coefficient ($r \approx +0.31$) indicates a **weak-to-moderate positive relationship** between CO2 and temperature in our dataset. Because this dataset is synthetic and was generated with an underlying warming trend, this correlation reflects the mathematical properties of our synthetic model rather than an empirical proof of the physical atmospheric greenhouse effect.

### 6. Security & Password Hashing
- User passwords are encrypted using **scrypt** (Werkzeug 3.0 default cryptographic password hashing), providing memory-hard protection against brute-force and dictionary attacks. Password hashes are never returned by API endpoints.

### 7. Storage Tier Protection (Atlas M0 512 MB Limit)
- **Constraint**: Free MongoDB Atlas M0 clusters provide 512 MB total storage.
- **Architectural Safeguards**:
  - Indexed queries on `(region, date)` to minimize scanning overhead.
  - **Time-to-Live (TTL) Index on `live_readings`**: Sensor stream documents automatically expire after 2 hours (`expireAfterSeconds: 7200`). This ensures real-time streaming can run continuously without ever exhausting cluster capacity.
  - Aggregates and ML predictions are pre-computed and stored compactly in separate collections.

### 8. Disk Space Management
- **Architectural Safeguards**:
  - The Python virtual environment `.venv` is created strictly inside the project directory (`earthscape-eproject/.venv`).
  - Pip installs are executed with `--no-cache-dir` using the local venv Python executable.
  - Node dependencies are strictly installed locally inside `frontend/` without global flags.
  - A dedicated cleanup script (`scripts/cleanup.py`) is provided to flush temporary bytecode and caches.

### 9. Proprietary Middleware → Flask REST API
- **Specification Reference**: Implicit middleware/service layer for API and business logic.
- **Replacement**: **Flask 3.0** REST API with JWT authentication, role-based access control (Admin/Analyst), and PyMongo aggregation routes.
- **Technical Justification**: Flask is lightweight, zero-dependency (beyond Werkzeug), and provides full control over authentication, rate limiting, and error handling without vendor lock-in.

### 10. Dual Database Connection (Atlas Primary + Local Fallback)
- **Specification Reference**: Cloud-hosted data storage with continuous availability.
- **Implementation**: `backend/db.py` reads two keys from `.env`:
  - `MONGO_URI` — primary, normally MongoDB Atlas (`mongodb+srv`, TLS via certifi).
  - `MONGO_URI_FALLBACK` — local MongoDB (`mongodb://127.0.0.1:27017/earthscape`).
- **Behaviour**: the primary is pinged once at process start (3-second budget). If it answers, that connection is used for the whole process; if not, the fallback opens and the app logs `[db] Connected using fallback database (local MongoDB).` Every route, script and test shares the same `get_db()` layer, so no code differs between the two modes. If both fail, the API returns the standard HTTP 503 without leaking connection details.
- **Why**: some evaluation and campus networks block outbound port 27017, and free Atlas M0 clusters pause after inactivity. Dual mode lets the exact same submission run on an unrestricted machine (Atlas) and on a restricted one (local server), with no source edits.
- **Note**: only one connection is active at a time; this is failover at startup, not replication. Both targets share the schema and the `backup/json_dump/` restore path.

---

*All assumptions verified against running codebase as of 2026-11-17.*