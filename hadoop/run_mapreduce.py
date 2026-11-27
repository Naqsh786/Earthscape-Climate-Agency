# Executes the Hadoop Streaming MapReduce pipeline: 1. Feeds clean climate data through
# mapper.py 2. Sorts intermediate key-value pairs (Hadoop shuffle/sort phase simulation)
# 3. Feeds sorted stream through reducer.py 4. Sa

import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
CLEAN_FILE = ROOT_DIR / "data" / "clean_data.csv"
OUTPUT_FILE = ROOT_DIR / "data" / "aggregates.csv"
MAPPER_SCRIPT = ROOT_DIR / "hadoop" / "mapper.py"
REDUCER_SCRIPT = ROOT_DIR / "hadoop" / "reducer.py"

def run_hadoop_streaming_job():
    print(" EarthScape Climate Agency - Hadoop MapReduce Job Runner")

    if not CLEAN_FILE.exists():
        print(f"[X] Error: Input file {CLEAN_FILE} not found. Run pipeline/clean_data.py first.")
        return None

    # Determine Python executable (prefer .venv python)
    venv_py = ROOT_DIR / ".venv" / "Scripts" / "python.exe"
    py_exec = str(venv_py) if venv_py.exists() else sys.executable

    start_dt = datetime.now(timezone.utc)
    start_time = time.time()
    print(f"[*] Starting MapReduce job at: {start_dt.isoformat()}")
    print(f"[*] Input Data: {CLEAN_FILE}")
    print(f"[*] Mapper: {MAPPER_SCRIPT}")
    print(f"[*] Reducer: {REDUCER_SCRIPT}")

    try:
        # Phase 1: Map Phase
        print("[1/3] Executing Map phase (reading CSV and generating key-value pairs)...")
        with open(CLEAN_FILE, "r", encoding="utf-8") as infile:
            map_proc = subprocess.Popen(
                [py_exec, str(MAPPER_SCRIPT)],
                stdin=infile,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            map_stdout, map_stderr = map_proc.communicate()

        if map_proc.returncode != 0:
            raise RuntimeError(f"Mapper failed with code {map_proc.returncode}: {map_stderr}")

        map_lines = [l for l in map_stdout.splitlines() if l.strip()]
        print(f"      - Mapper produced {len(map_lines):,} intermediate key-value pairs.")

        # Phase 2: Shuffle & Sort Phase
        print("[2/3] Simulating Hadoop Shuffle & Sort phase (sorting by composite key)...")
        # In Hadoop, keys are sorted alphabetically before being delivered to reducers
        sorted_lines = sorted(map_lines, key=lambda x: x.split("\t")[0])
        sorted_input = "\n".join(sorted_lines) + "\n"

        # Phase 3: Reduce Phase
        print("[3/3] Executing Reduce phase (computing aggregate statistics)...")
        reduce_proc = subprocess.Popen(
            [py_exec, str(REDUCER_SCRIPT)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        reduce_stdout, reduce_stderr = reduce_proc.communicate(input=sorted_input)

        if reduce_proc.returncode != 0:
            raise RuntimeError(f"Reducer failed with code {reduce_proc.returncode}: {reduce_stderr}")

        # Save aggregated CSV
        OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(OUTPUT_FILE, "w", encoding="utf-8") as outfile:
            outfile.write(reduce_stdout)

        end_dt = datetime.now(timezone.utc)
        duration_sec = round(time.time() - start_time, 3)
        agg_rows = len([l for l in reduce_stdout.splitlines() if l.strip()]) - 1  # exclude header

        job_log = {
            "job_name": "Hadoop_MapReduce_Regional_Monthly_Aggregates",
            "start_time": start_dt.isoformat(),
            "end_time": end_dt.isoformat(),
            "duration_seconds": duration_sec,
            "input_records": len(map_lines),
            "output_aggregates": agg_rows,
            "status": "SUCCESS"
        }

        print(f"\n[+] MapReduce Job Completed Successfully!")
        print(f"    - Execution Time: {duration_sec} seconds")
        print(f"    - Output File: {OUTPUT_FILE}")
        print(f"    - Aggregated Rows: {agg_rows}")
        return job_log

    except Exception as exc:
        end_dt = datetime.now(timezone.utc)
        duration_sec = round(time.time() - start_time, 3)
        job_log = {
            "job_name": "Hadoop_MapReduce_Regional_Monthly_Aggregates",
            "start_time": start_dt.isoformat(),
            "end_time": end_dt.isoformat(),
            "duration_seconds": duration_sec,
            "status": "FAILED",
            "error": str(exc)
        }
        print(f"\n[X] MapReduce Job Failed: {exc}")
        return job_log

if __name__ == "__main__":
    run_hadoop_streaming_job()

