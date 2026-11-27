#!/usr/bin/env bash
#
# EarthScape Climate Agency - run the project's existing mapper.py and reducer.py
# on a real single node Hadoop (HDFS + Hadoop Streaming) inside WSL2.
#
# This is a DEMO/PROOF helper only. It never touches the application, the
# backend, the frontend or data/aggregates.csv: it reads the 25 partitions in
# hadoop/hdfs_storage, writes them to HDFS, runs the job and saves a copy of the
# result under hadoop/real_hadoop/output/.
#
# Run it inside Ubuntu (WSL), not from cmd.exe or PowerShell:
#
#     bash /mnt/d/coding/earthscape-eproject/hadoop/real_hadoop/run_on_hadoop.sh
#
# Optional overrides:  PROJECT_ROOT  HDFS_ROOT  EXPECTED_ROWS
#
# Exit codes: 0 = row count OK (prints OK), 2 = row count mismatch, 3 = setup problem.

set -euo pipefail

PROJECT_ROOT="${PROJECT_ROOT:-/mnt/d/coding/earthscape-eproject}"
HDFS_ROOT="${HDFS_ROOT:-/climate}"
EXPECTED_ROWS="${EXPECTED_ROWS:-300}"

SRC_DIR="$PROJECT_ROOT/hadoop"
PARTITION_DIR="$SRC_DIR/hdfs_storage"
OUT_DIR="$SRC_DIR/real_hadoop/output"
JOB_DIR="$OUT_DIR/job"
LOCAL_OUT="$OUT_DIR/hadoop_output.csv"
JOB_LOG="$OUT_DIR/job.log"

fail() {
  local message="$1"
  local code="${2:-3}"
  echo "[FAIL] $message" >&2
  exit "$code"
}

echo "== EarthScape Climate Agency - Hadoop Streaming job (real HDFS) =="
echo "project    : $PROJECT_ROOT"
echo "input      : $PARTITION_DIR"
echo "hdfs root  : $HDFS_ROOT"
echo "expected   : $EXPECTED_ROWS aggregate rows"
echo

# ---------------------------------------------------------------- 1. checks --
command -v hadoop >/dev/null 2>&1 \
  || fail "hadoop is not on PATH - source ~/.bashrc or check HADOOP_HOME" 3
command -v python3 >/dev/null 2>&1 \
  || fail "python3 is missing - sudo apt install python3" 3
[ -n "${HADOOP_HOME:-}" ] \
  || fail "HADOOP_HOME is not set - see hadoop-env.snippet.sh" 3
[ -d "$PARTITION_DIR" ] \
  || fail "partition directory not found: $PARTITION_DIR" 3

mapfiles=$(find "$PARTITION_DIR" -type f -name data.csv | wc -l | tr -d ' ')
[ "$mapfiles" -eq 25 ] \
  || fail "expected 25 partition files under $PARTITION_DIR, found $mapfiles" 3
echo "[ok] 25 partition files found locally"

hdfs dfs -ls / >/dev/null 2>&1 \
  || fail "HDFS is not reachable - start it with start-dfs.sh and retry" 3
echo "[ok] HDFS is reachable"

# A freshly formatted NameNode leaves the cluster in safe mode for a few
# seconds; the job would fail with "Cannot create directory" until it clears.
safemode=$(hdfs dfsadmin -safemode get 2>/dev/null | awk '{print $NF}' || true)
if [ "$safemode" = "ON" ]; then
  echo "[..] NameNode is in safe mode, waiting up to 90s"
  for _ in $(seq 1 18); do
    sleep 5
    safemode=$(hdfs dfsadmin -safemode get 2>/dev/null | awk '{print $NF}' || true)
    [ "$safemode" = "OFF" ] && break
  done
  [ "$safemode" = "OFF" ] || fail "NameNode is still in safe mode" 3
fi
echo "[ok] NameNode is not in safe mode"

streaming_jar=$(ls "$HADOOP_HOME"/share/hadoop/tools/lib/hadoop-streaming-*.jar 2>/dev/null | head -n 1 || true)
[ -n "$streaming_jar" ] \
  || fail "hadoop-streaming jar not found under \$HADOOP_HOME/share/hadoop/tools/lib" 3
echo "[ok] streaming jar: $streaming_jar"
echo

# ------------------------------------------------------------- 2. HDFS input --
echo "[1/4] Creating $HDFS_ROOT and copying the partitions into HDFS"
hdfs dfs -mkdir -p "$HDFS_ROOT/input"
for year_dir in "$PARTITION_DIR"/year=*; do
  [ -d "$year_dir" ] || continue
  year_name=$(basename "$year_dir")
  for region_dir in "$year_dir"/region=*; do
    [ -d "$region_dir" ] || continue
    region_name=$(basename "$region_dir")
    hdfs dfs -mkdir -p "$HDFS_ROOT/input/$year_name/$region_name"
    hdfs dfs -put -f "$region_dir/data.csv" "$HDFS_ROOT/input/$year_name/$region_name/data.csv"
  done
done
copied=$(hdfs dfs -ls -R "$HDFS_ROOT/input" | grep -c "data.csv" || true)
echo "[ok] $copied partition files now in HDFS"
echo

# ------------------------------------------------------- 3. task scripts ------
# The project copies are CRLF (Windows). CPython 3 accepts CRLF source, so this
# is not a fix for a bug - it is a belt-and-braces copy so the job never depends
# on line-ending tolerance, and the originals stay untouched.
echo "[2/4] Preparing LF copies of mapper.py and reducer.py for the job"
mkdir -p "$OUT_DIR" "$JOB_DIR"
sed 's/\r$//' "$SRC_DIR/mapper.py" > "$JOB_DIR/mapper.py"
sed 's/\r$//' "$SRC_DIR/reducer.py" > "$JOB_DIR/reducer.py"
echo "[ok] job scripts staged in $JOB_DIR"
echo

# ------------------------------------------------------------- 4. run job ----
echo "[3/4] Running the MapReduce job"
hdfs dfs -rm -r -f -skipTrash "$HDFS_ROOT/output" >/dev/null 2>&1 || true

# -D mapreduce.job.reduces=1 is required: reducer.py prints its CSV header once
# per reducer invocation, so more than one reducer would produce extra header
# lines and split the 300 rows over several part files.
hadoop jar "$streaming_jar" \
  -D mapreduce.job.name=EarthScape_Regional_Monthly_Aggregates \
  -D mapreduce.job.reduces=1 \
  -files "$JOB_DIR/mapper.py,$JOB_DIR/reducer.py" \
  -mapper "python3 mapper.py" \
  -reducer "python3 reducer.py" \
  -input "$HDFS_ROOT/input" \
  -output "$HDFS_ROOT/output" 2>&1 | tee "$JOB_LOG"

hdfs dfs -test -d "$HDFS_ROOT/output" \
  || fail "the job produced no output directory - read $JOB_LOG" 3
echo "[ok] job output directory exists in HDFS"
echo

# ------------------------------------------------------- 5. fetch and count ---
echo "[4/4] Fetching the output and counting rows"
mkdir -p "$OUT_DIR"
# tr -d '\r'      : strip any CR that survived the copy
# sed trailing ws : Hadoop Streaming appends the key/value separator (a TAB) to
#                   every line because reducer.py emits a whole CSV line as the
#                   key with an empty value, so each line ends with "\t".
hdfs dfs -cat "$HDFS_ROOT/output"/part-* \
  | tr -d '\r' \
  | sed 's/[[:space:]]*$//' \
  > "$LOCAL_OUT"

total=$(awk 'NF > 0' "$LOCAL_OUT" | wc -l | tr -d ' ')
headers=$(awk 'NF > 0 && /^region,year_month/' "$LOCAL_OUT" | wc -l | tr -d ' ')
rows=$(awk 'NF > 0 && !/^region,year_month/' "$LOCAL_OUT" | wc -l | tr -d ' ')
parts=$(hdfs dfs -ls "$HDFS_ROOT/output"/part-* | wc -l | tr -d ' ')

echo "part files  : $parts"
echo "header lines: $headers (expected 1 - one reducer)"
echo "data rows   : $rows (expected $EXPECTED_ROWS)"
echo "saved to    : $LOCAL_OUT"
echo "job log     : $JOB_LOG"
echo

if [ "$headers" -ne 1 ]; then
  echo "[!] more than one header line: check that mapreduce.job.reduces is 1"
fi

if [ "$rows" -eq "$EXPECTED_ROWS" ]; then
  echo "OK"
  echo
  echo "Next:  python3 $OUT_DIR/compare_output.py"
  exit 0
fi

echo "MISMATCH"
echo "The row count is not $EXPECTED_ROWS - run compare_output.py for details."
exit 2
