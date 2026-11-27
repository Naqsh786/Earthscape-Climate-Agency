#!/usr/bin/env bash
# ==============================================================================
# EarthScape Climate Agency - Hadoop Streaming Cluster Submission Script
# ==============================================================================
# This shell script demonstrates how the mapper.py and reducer.py scripts
# are submitted to a production multi-node Apache Hadoop YARN cluster.
#
# Prerequisites:
# 1. Hadoop cluster running with HDFS and YARN.
# 2. Climate dataset loaded in HDFS: /earthscape/raw_climate/
# ==============================================================================

# Locate Hadoop Streaming JAR
HADOOP_STREAMING_JAR=$(find /usr/lib/hadoop* /opt/hadoop* -name "hadoop-streaming*.jar" 2>/dev/null | head -n 1)

if [ -z "$HADOOP_STREAMING_JAR" ]; then
    echo "[!] Hadoop streaming JAR not found in standard paths. Set HADOOP_STREAMING_JAR manually."
    HADOOP_STREAMING_JAR="/usr/local/hadoop/share/hadoop/tools/lib/hadoop-streaming-3.3.6.jar"
fi

INPUT_DIR="/earthscape/hdfs_storage/year=*/*"
OUTPUT_DIR="/earthscape/output/aggregates_$(date +%Y%m%d_%H%M%S)"

echo "[*] Submitting Hadoop MapReduce Streaming Job..."
echo "    - Input: $INPUT_DIR"
echo "    - Output: $OUTPUT_DIR"

hadoop jar "$HADOOP_STREAMING_JAR" \
    -files mapper.py,reducer.py \
    -mapper "python3 mapper.py" \
    -reducer "python3 reducer.py" \
    -input "$INPUT_DIR" \
    -output "$OUTPUT_DIR"

echo "[+] Job complete! Results saved in HDFS at: $OUTPUT_DIR"

