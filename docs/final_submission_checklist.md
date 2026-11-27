# EarthScape Climate Agency — Final Submission Checklist

**Aptech Semester 6 Final eProject — Big Data: EarthScape Climate Agency**

This checklist maps every requirement from the Aptech specification (`spec/Big Data-EarthScape_Climate_Agency.docx`) and the Student Guide (`spec/Readme-Student Guide-eProject Process.txt`) to the deliverables in this repository.

> **IMPORTANT**: Per Aptech rules, **ONLY ONE SUBMISSION IS ALLOWED**. Ensure everything is verified before submitting.

---

## 1. Source Code

| Spec Requirement | Status | Location |
|------------------|--------|----------|
| Complete Python backend (Flask REST API, JWT auth, RBAC) | ✅ Complete | `backend/` |
| Data ingestion & cleaning pipeline | ✅ Complete | `data/generate_dataset.py`, `pipeline/clean_data.py` |
| Hadoop HDFS partitioning & MapReduce simulation | ✅ Complete | `hadoop/` |
| MongoDB Atlas layer with indexes & TTL | ✅ Complete | `backend/db.py`, `backend/init_db.py` |
| Machine Learning pipeline (Linear Regression, Isolation Forest, Pearson) | ✅ Complete | `ml/` |
| Real-time alert engine with dynamic thresholds | ✅ Complete | `pipeline/alert_engine.py`, `scripts/live_feed.py` |
| React 19 + Vite frontend (Dashboard, ML Insights, Alerts, Feedback, Admin) | ✅ Complete | `frontend/src/` |
| Automation scripts (pipeline, backup, restore, tests, launchers) | ✅ Complete | `scripts/` |

---

## 2. Documentation

| Spec Requirement | Status | Location |
|------------------|--------|----------|
| **Problem Definition** | ✅ Complete | `docs/project_report.md` §1 |
| **Design Specifications** | ✅ Complete | `docs/project_report.md` §3-§5 |
| **Diagrams** | | |
| - Context DFD (Level 0) | ✅ Complete | `docs/diagrams.md` §1 (Mermaid source + explanation) |
| - Level 1 DFD | ✅ Complete | `docs/diagrams.md` §2 |
| - System Flowchart | ✅ Complete | `docs/diagrams.md` §3 |
| **Source Code Documentation** | ✅ Complete | Inline docstrings + `docs/developer_guide.md` |
| **Test Data Used** | ✅ Complete | `docs/project_report.md` §7, `docs/test_cases_and_results.md` |
| **Project Installation Instructions** | ✅ Complete | `docs/project_report.md` §8, `docs/user_guide.md` §1, `docs/credentials.md` §5 |
| **ReadMe with Assumptions** | ✅ Complete | `README.md`, `docs/assumptions.md` |
| **User Guide with 10 FAQs** | ✅ Complete | `docs/user_guide.md` §8 |
| **Developer Guide** | ✅ Complete | `docs/developer_guide.md` |
| **Video Demonstration Script** | ✅ Complete | `docs/video_demonstration_script.md` |
| **MongoDB Schema Reference** | ✅ Complete | `docs/mongodb_schema.md` |
| **Viva Cheatsheet (30 Q&A)** | ✅ Complete | `docs/viva_cheatsheet.md` |

---

## 3. Login Credentials & Database Access

| Spec Requirement | Status | Location |
|------------------|--------|----------|
| Demo Application Logins (Admin, Analyst) | ✅ Complete | `docs/credentials.md` §1 |
| Database Access Guide (Atlas + Local) | ✅ Complete | `docs/credentials.md` §2-§3 |
| Evaluator Setup Instructions | ✅ Complete | `docs/credentials.md` §2-§5 |

---

## 4. Database Backup

| Spec Requirement | Status | Location |
|------------------|--------|----------|
| Universal JSON Backup (all 11 collections) | ✅ Complete | `backup/json_dump/` |
| Backup Manifest (counts, timestamps) | ✅ Complete | `backup/backup_manifest.json` |
| Restore Script (`restore_mongodb.py`) | ✅ Complete | `scripts/restore_mongodb.py` |
| Backup/Restore Integrity Test | ✅ Complete | `scripts/test_backup_restore.py` |

---

## 5. Status Reports (Aptech Excel Forms)

| Spec Requirement | Status | Location |
|------------------|--------|----------|
| Status Report 1 (1st submission) | Draft - student must fill the Excel forms | `docs/status_report_1.md` |
| Status Report 2 (Final submission) | Draft - student must fill the Excel forms | `docs/status_report_2.md` |
| Student Feedback Form | Draft - student must fill the Excel forms | `docs/feedback_form_draft.md` |

> **Note**: The Excel forms (`spec/eProject_Status_Report(V1).xls`, `spec/eProject_Feeback_Form.xls`) must be filled by the student using the text in the `.md` files above. Placeholders `[Your Full Name]`, `[Your Enrollment No.]`, `[Your Curriculum]`, `[Your Centre Name]`, `[DD/MMM/YYYY]` must be filled in.

---

## 6. Demo Video

| Spec Requirement | Status | Location |
|------------------|--------|----------|
| Video Demonstration Script (3-5 min) | ✅ Complete | `docs/video_demonstration_script.md` |

> **Note**: The actual video recording is **student to do**. Name it `<same prefix>_EarthScape_Demo.mp4` so it matches the ZIP, and keep it 3–5 minutes, MP4/H.264, 1080p, voiceover in English. The script in `docs/video_demonstration_script.md` gives scene-by-scene actions, narration and timings.

---

## 7. Testing & Quality Assurance

| Spec Requirement | Status | Location |
|------------------|--------|----------|
| Automated API Test Suite (52 checks) | ✅ Complete | `scripts/test_api.py` — **52/52 passed** on 2026-11-23 (run against local MongoDB) |
| Formal Test Cases (23 cases) | ✅ 23 of 23 PASS | `docs/test_cases_and_results.md` |
| Manual Browser Checklist (16 points) | All 16 points re-verified live on 2026-11-23 (Admin + Analyst sessions); student re-runs before the demo | `docs/test_cases_and_results.md` §2 |
| Backup/Restore Integrity Test | ✅ Included | `scripts/test_backup_restore.py` (re-run before the demo: `.\.venv\Scripts\python scripts\test_backup_restore.py`) |
| Database Error Handling (clean HTTP 503) | ✅ Verified | `docs/test_cases_and_results.md` TC-22 |
| Local MongoDB offline mode (no port 27017 access) | ✅ Working | `scripts/start_local_mongodb.bat`, 13,457 documents restored and served |
| Security Audit (scrypt, JWT, no hardcoded secrets) | ✅ Verified | `docs/test_cases_and_results.md` TC-13, TC-14 |
| Encoding Safety (Windows cp1252) | ✅ Verified | Clean-room test passed |

---

## 8. Submission Package

| Item | Status | Details |
|------|--------|---------|
| Single ZIP Archive | ✅ Created | `BATCH_GROUP_BigData_EarthScape_Climate_Agency.zip` (171 entries, ~9.4 MB compressed, ~13.5 MB uncompressed — includes the report DOCX and 20 screenshots) |
| Submission DOCX | ✅ Complete | `EarthScape_Climate_Agency_Documentation.docx` (38 pages: report, 23 tables, UI + code screenshots, team record, credentials, running guide) |
| ZIP Naming Convention | ⚠️ **Student to do** | Rebuild with the real Batch/Group: `.venv\Scripts\python.exe scripts\make_zip.py --prefix BATCH_XX_GROUP_Y` (env var `EARTHSCAPE_BATCH_GROUP` also works) |
| Filled `.env` inside the ZIP | ✅ Included on purpose | Project root `.env` (Atlas in `MONGO_URI`, local in `MONGO_URI_FALLBACK`, `JWT_SECRET_KEY`) is shipped so the evaluator can run immediately; it stays gitignored, so it never goes to GitHub |
| Secret Scan | ✅ Passed | No real secrets in version-controlled files; `.env.example` uses placeholders only |
| Excluded from ZIP | ✅ Verified | `.venv/`, `node_modules/`, `frontend/dist/`, `__pycache__/`, `*.log`, `.git/`, `.local-mongo/`, `scripts/dev_only/`, `.preview/`, previous `*.zip` archives |
| One-click run (no venv shipped) | ✅ Added | `RUN_PROJECT.bat` auto-creates `.venv`, installs `requirements.txt` and runs `npm install` on first launch; `STOP_PROJECT.bat` stops every service |
| Clean-room Test | ✅ Passed | Extracted to `D:\temp eval test` (space in path), venv created, deps installed, frontend built in 317ms, **35 project .py files** compile, `scripts\run_pipeline.bat` runs with space in path showing clear "MONGO_URI is placeholder" message, `scripts\run_pipeline.py --help` works, all scripts run in cp1252 mode — **no encoding crashes** |
| Launcher test | `scripts\start_all.bat check` verified 2026-11-23 (environment, Node, deps, ports read correctly); full cold-start on a machine without `.venv` still to be repeated by the student before submitting | `RUN_PROJECT.bat`, `scripts/start_all.bat` |

---

## 9. Open Items (Student To Do)

| Item | Action Required |
|------|-----------------|
| **Batch/Group Name** | Get the exact batch + group from the centre, then run `.venv\Scripts\python.exe scripts\make_zip.py --prefix BATCH_XX_GROUP_Y` (do not edit the script) |
| **Excel Status Report 1** | Fill `docs/status_report_1.md` placeholders into `spec/eProject_Status_Report(V1).xls` |
| **Excel Status Report 2** | Fill `docs/status_report_2.md` placeholders into `spec/eProject_Status_Report(V1).xls` |
| **Excel Feedback Form** | Fill `docs/feedback_form_draft.md` placeholders into `spec/eProject_Feeback_Form.xls` |
| **Demo Video Recording** | Record screen following `docs/video_demonstration_script.md`, export as MP4 |
| **Manual Browser Checklist** | Re-run the 16-point checklist in `docs/test_cases_and_results.md` §2 before the demo |
| **Evaluator MongoDB User** | Create a dedicated Atlas user (`eval_user`) per `docs/credentials.md` §2 and add its Atlas IP whitelist entry, or rely on the shipped local MongoDB mode |
| **Final ZIP Naming** | Re-run `scripts/make_zip.py --prefix <batch_group>` and verify the new file name + 171 entries |
| **Demo Video File** | Save the recording as `EarthScape_Demo.mp4` in the project root, then rebuild the ZIP so it is included automatically |

---

## 10. Compliance Statement

- ✅ **100% Free & Open Source**: Zero Docker, zero paid APIs, zero cloud bills
- ✅ **No Real Secrets in Git**: `.env` is gitignored, so the repository only shows `.env.example`; the submission ZIP deliberately contains one filled `.env` (Aptech needs working credentials) and the ZIP must be treated as confidential
- ✅ **Security**: scrypt hashing (Werkzeug 3.0), JWT auth, RBAC, clean HTTP 503 on DB failure
- ✅ **Honest Disclosure**: Synthetic data, local Hadoop simulation, correlation caveats documented
- ✅ **Single Submission Rule Acknowledged**: Only one ZIP will be submitted

---

*Generated: 2026-11-14*
*All paths relative to repository root `<project folder>`*