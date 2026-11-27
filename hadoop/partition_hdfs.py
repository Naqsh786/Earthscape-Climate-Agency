# Simulates HDFS partitioning strategy by organizing cleaned records into partition
# directories formatted as: hadoop/hdfs_storage/year=YYYY/region=REGION/data.csv This
# mirrors Apache Hive / Spark / HDFS partitioned data la

import os
from pathlib import Path
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
CLEAN_FILE = ROOT_DIR / "data" / "clean_data.csv"
HDFS_ROOT = ROOT_DIR / "hadoop" / "hdfs_storage"

def partition_data_for_hdfs(clean_file=CLEAN_FILE, hdfs_root=HDFS_ROOT):
    print(f"[*] Reading cleaned data from: {clean_file}")
    if not clean_file.exists():
        print(f"[!] Clean file {clean_file} does not exist. Run pipeline/clean_data.py first.")
        return 0

    df = pd.read_csv(clean_file)
    df["year"] = pd.to_datetime(df["date"]).dt.year

    partitions_created = 0
    total_records = 0

    # Group by partition keys: year and region
    for (year, region), group_df in df.groupby(["year", "region"]):
        partition_dir = hdfs_root / f"year={year}" / f"region={region.replace(' ', '_')}"
        partition_dir.mkdir(parents=True, exist_ok=True)
        partition_file = partition_dir / "data.csv"
        group_df.to_csv(partition_file, index=False)
        partitions_created += 1
        total_records += len(group_df)

    print(f"[+] HDFS Partitioning Complete:")
    print(f"    - Target Root: {hdfs_root}")
    print(f"    - Total Partitions Created: {partitions_created}")
    print(f"    - Total Partitioned Records: {total_records:,}")
    return partitions_created

if __name__ == "__main__":
    partition_data_for_hdfs()

