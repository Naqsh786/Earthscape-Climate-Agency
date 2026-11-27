# Evidence checklist - real Hadoop run (WSL2, single node)

> **NOT USED — real Hadoop was dropped by decision.** After review with the mentor, the working
> local Hadoop Streaming simulation was accepted as the delivered implementation, so no WSL2 /
> HDFS / YARN run was performed and none of the screenshots below exist. This page is kept only as
> a reference for a future attempt; it is **not** a list of pending deliverables and must not be
> read as evidence. See `docs/hadoop_documentation_wording.md` for the wording that is actually
> used in the report.

Every item below is something the marker or the viva panel can be shown. Capture it **when the
step happens**; do not reconstruct it afterwards from memory. Suggested folder for the captures:
`docs/evidence/hadoop/` (create it only when you actually capture something).

If the run does not reach the end, keep whatever you have and label it honestly - a partial set
with correct labels is worth more than a full set that cannot be reproduced.

## 1. Screenshots and terminal outputs

| # | What to capture | Exact command / place | What it proves | Suggested file |
| --- | --- | --- | --- | --- |
| 1 | WSL2 distro on `D:` | PowerShell: `wsl -l -v` | the Linux environment really is WSL **version 2**, running from the `D:` drive | `01_wsl_list.png` |
| 2 | Java and Python versions | Ubuntu: `java -version; python3 --version` | the runtime Hadoop's tasks use | `02_java_python.png` |
| 3 | Hadoop version | Ubuntu: `hadoop version` | the exact release (3.3.x) and the JDK it binds to | `03_hadoop_version.png` |
| 4 | Passwordless ssh | Ubuntu: `ssh -o StrictHostKeyChecking=no localhost 'echo ssh-ok'` | the single node can start its own daemons | `04_ssh_localhost.png` |
| 5 | Running daemons | Ubuntu: `jps` | `NameNode`, `DataNode`, `SecondaryNameNode` are alive | `05_jps.png` |
| 6 | Live DataNode | Ubuntu: `hdfs dfsadmin -report` | one **live** DataNode, capacity, no under-replication | `06_dfsadmin_report.png` |
| 7 | NameNode web UI | Browser: `http://localhost:9870` → Overview tab | HDFS started successfully, 1 live node, the block/space summary | `07_namenode_ui.png` |
| 8 | Data in HDFS | Ubuntu: `hdfs dfs -ls -R /climate/input` | the 25 partitions (`year=/region=/data.csv`) are stored in HDFS, with block size and replication columns visible | `08_hdfs_input_ls.png` |
| 9 | File count | Ubuntu: `hdfs dfs -ls -R /climate/input \| grep -c data.csv` | exactly `25` files were uploaded | `09_hdfs_file_count.png` |
| 10 | Job submission | Ubuntu: the `hadoop jar ... -mapper "python3 mapper.py" ...` line from the README | the same scripts, run by Hadoop Streaming | `10_job_command.png` |
| 11 | Job counters | the tail of the job output (or the job's "Counters" in the UI) | `Map input records ≈ 9,155` (9,130 rows + 25 headers) and `Reduce output records = 301` (300 aggregates + the reducer's header) | `11_job_counters.png` |
| 12 | Output in HDFS | Ubuntu: `hdfs dfs -ls /climate/output` | one `part-*` file, size in bytes, replication 1 | `12_hdfs_output_ls.png` |
| 13 | Output line count | Ubuntu: `hdfs dfs -cat /climate/output/part-* \| wc -l` | 301 lines (300 rows + header) straight from HDFS | `13_output_wc.png` |
| 14 | A few output rows | Ubuntu: `hdfs dfs -cat /climate/output/part-* \| head -5` | real CSV rows: `region,year_month,avg_temp,...` | `14_output_head.png` |
| 15 | Comparison result | `python hadoop/real_hadoop/compare_output.py` | `PASS`, 300 rows, 300 matched keys, max absolute delta `0.0000` for every column | `15_compare_pass.png` |
| 16 | Mode evidence (only if YARN was used) | Ubuntu: `jps` after `start-yarn.sh`, plus the `application_...` id in the job output | whether the job ran on YARN or on Hadoop's LocalJobRunner - **this decides the wording in the report** | `16_yarn_or_local.png` |

## 2. Text files to keep (small, and they survive a dead cluster)

- `hadoop/real_hadoop/output/hadoop_output.csv` - the job's own output, fetched from HDFS.
- `hadoop/real_hadoop/output/job.log` - the full Streaming job output written by
  `run_on_hadoop.sh` (contains the counters and any warning).
- `~/hadoop-3.3.6/etc/hadoop/core-site.xml` and `hdfs-site.xml` **as copied** - they show the
  configuration actually used (they contain no secrets).

## 3. What NOT to claim

- Do not say "Hadoop cluster" if it was one machine: it is a **single node**.
- Do not say "YARN" unless item 16 shows a ResourceManager and an `application_...` id; the
  default path in the README runs the job through `LocalJobRunner` (still real HDFS, real map,
  real reduce, real sort, but no YARN daemons).
- Do not say the application uses HDFS or Hadoop. The app keeps
  `hadoop/run_mapreduce.py` (`mapper.py | sort | reducer.py`); the real run is a **separate
  proof** that the same mapper and reducer behave identically on HDFS.
- Do not claim a replication factor above 1, or block counts you did not see in the UI.

## 4. Viva questions and answers

**Q1. How does HDFS store a file - blocks and replicas?**
A file is cut into fixed-size blocks; `dfs.blocksize` is 128 MB here
(`hadoop/real_hadoop/hdfs-site.xml`). Each block is stored as an independent unit on a DataNode,
and each block is replicated `dfs.replication` times (1 in our single-node setup). The NameNode
holds the metadata (which file, which blocks, which DataNodes hold them); the block contents
never pass through it. Our input is a few hundred KB, so every partition file is a single block
far below the 128 MB limit.

**Q2. What do the NameNode and the DataNode do?**
The NameNode is the master: it keeps the namespace (directories, file-to-block map, block
locations, permissions, edit log plus fsimage) and hands out block locations. The DataNode is
the worker: it stores the actual block files, serves reads and writes on request, and sends
heartbeats and block reports so the NameNode knows it is alive and which blocks it holds. In our
demo `jps` shows one of each, plus a SecondaryNameNode that only checkpoints the NameNode's edit
log - it is not a backup NameNode.

**Q3. What is Hadoop Streaming?**
A way to run any executable as a mapper or reducer without writing Java. Hadoop launches the
program as a subprocess, feeds it input lines on stdin, and reads `key<TAB>value` lines from
stdout. Everything else - splitting the input, the shuffle, the sort by key, the grouping by
key, the output commit - is done by Hadoop. Our `mapper.py` emits `region#YYYY-MM<TAB>temp,rain,co2,1`
(`hadoop/mapper.py:40`) and `reducer.py` aggregates each key group
(`hadoop/reducer.py:41-63`), so both are ordinary stdin/stdout programs that happen to be
written in Python.

**Q4. Why is replication 1 here?**
Because there is exactly one DataNode. Any value above 1 would make every block permanently
under-replicated, so HDFS would keep reporting missing replicas and could stay in safe mode. On a
real cluster the default is 3, which survives the loss of two machines; with one machine,
replication 3 would just triple the disk use and prove nothing. Say it as a deliberate
single-node choice, not as a general recommendation.

**Q5. What is the difference from our local simulation?**
The simulation in `hadoop/run_mapreduce.py` is a single Windows process: it pipes
`data/clean_data.csv` through `mapper.py`, sorts the intermediate lines in Python with
`sorted(..., key=key)` (`hadoop/run_mapreduce.py:58`) and pipes them into `reducer.py`. The real
run stores the 25 partitions as HDFS blocks on a DataNode, has the NameNode track them, and lets
Hadoop do the split, the shuffle, the sort and the reduce grouping, with the same two scripts as
`-mapper` and `-reducer`. The output must therefore be identical: 300 rows, compared column by
column with a 0.01 tolerance by `hadoop/real_hadoop/compare_output.py`. The application keeps
the simulation because it needs no cluster, no Java and no WSL - that is portability, not a
shortcut in the algorithm.

**Q6 (likely follow-up). Why one reducer?**
`reducer.py` prints its CSV header when it starts (`hadoop/reducer.py:17`), so N reducers produce
N header lines and N part files. One reducer gives one header, one part file and a single sorted
stream that `compare_output.py` can compare directly with `data/aggregates.csv`.
