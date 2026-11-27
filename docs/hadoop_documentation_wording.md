# Hadoop wording — FINAL (use this one)

**Decision (final):** no real Hadoop / WSL2 / HDFS run was attempted. After review with the mentor,
the working single-machine Hadoop Streaming simulation is accepted as the delivered implementation.
Use the paragraph below in `docs/assumptions.md` §3, `docs/project_report.md` and the viva answers.

> **MapReduce implementation.** The MapReduce stage is implemented as a genuine mapper/reducer pair
> (`hadoop/mapper.py`, `hadoop/reducer.py`) driven by `hadoop/run_mapreduce.py`, which reproduces the
> Hadoop Streaming protocol: the mapper reads CSV lines from standard input and emits
> `region#year_month<TAB>temperature,rainfall,co2,1` pairs, the intermediate pairs are sorted by key
> (the shuffle and sort phase), and the reducer aggregates each key group into the 300 regional
> monthly records in `data/aggregates.csv`. Input is laid out with HDFS-style partitioning
> (`hadoop/hdfs_storage/year=YYYY/region=REGION/data.csv`, 25 partitions, 9,130 records). The data
> volume is deliberately small so the whole pipeline runs on one ordinary Windows laptop with no
> Java, no WSL2 and no cluster. No HDFS, YARN or cluster figures are claimed: the numbers quoted
> (9,130 records, 25 partitions, 300 aggregates, 5 regions, 60 months) are all produced by this
> local run.

Short version for the viva sheet:

> MapReduce is a real mapper and reducer over the Hadoop Streaming stdin/stdout contract with an
> explicit shuffle-and-sort step, executed locally with HDFS-style partitioning. It was verified
> locally end to end; a real cluster was out of scope for this submission, so no cluster results are
> claimed.

**Rules:** never say the job ran on Hadoop/HDFS/YARN; never show a half-started cluster as evidence;
if asked "why not a real cluster?", answer with the portability reason below.

---

## If the decision ever changes (not used now)

Only if a real run actually happens, replace the paragraph above with the matching variant below and
fill the slots `[DATE]`, `[HADOOP VERSION]`, `[MODE]` (`LocalJobRunner` or `YARN`), `[JOB ID]`.
Delete the sentences that do not apply.

### (A) If the real Hadoop run succeeded

> **Real Hadoop verification (single node, WSL2).** In addition to the in-application MapReduce
> step, the same `hadoop/mapper.py` and `hadoop/reducer.py` were executed unchanged on a real
> Apache Hadoop [HADOOP VERSION] installation on [DATE], running as a single node inside Ubuntu
> on WSL2 on one laptop. The 25 partitions from `hadoop/hdfs_storage/` were uploaded to HDFS
> under `/climate/input`, stored as HDFS blocks on a single DataNode with replication factor 1,
> and the job was submitted with Hadoop Streaming in [MODE] mode, job id [JOB ID]. The job read
> 9,130 records and produced 300 regional monthly aggregates, compared row by row against
> `data/aggregates.csv` with a 0.01 tolerance; every value matched. This run is a separate
> verification exercise: the deployed application deliberately keeps the lightweight local
> simulation (`hadoop/run_mapreduce.py`) so it runs on any machine without Java or WSL2. Both
> paths use the same mapper and the same reducer, which is why their outputs are identical.

**Check before pasting:** if the job ran through `LocalJobRunner`, write "Hadoop's LocalJobRunner
(no YARN daemons)" and do **not** use the word "cluster" or "YARN". A single machine is a single
node, and replication 1 must be described as a choice forced by having one DataNode.

### (B) If a real run was attempted and failed

> **MapReduce implementation and verification.** The MapReduce stage is implemented as a
> mapper/reducer pair (`hadoop/mapper.py`, `hadoop/reducer.py`) driven by
> `hadoop/run_mapreduce.py`, reproducing the Hadoop Streaming protocol (mapper → sort → reducer)
> and producing the 300 regional monthly records in `data/aggregates.csv`. A separate attempt to
> run the identical scripts on a real single-node Apache Hadoop installation inside WSL2 was made
> on [DATE] and did not reach a completed job: [ONE SENTENCE: the exact blocker, e.g. "the
> DataNode never registered with the NameNode, so the cluster did not leave safe mode"]. No result
> from that attempt is reported as a real Hadoop run; the verified figures come from the local
> simulation.

**Rules for (B):** state the blocker in one plain sentence, never imply the job ran, never show a
half-started cluster as evidence, and do not delete the paragraph if the attempt genuinely happened.

---

## Notes that apply to every version

- The application never depends on Hadoop: the launcher, the API and the frontend use
  `data/aggregates.csv`, which `hadoop/run_mapreduce.py` produces. Nothing in `hadoop/real_hadoop/`
  is imported by the app.
- Numbers to quote are the ones in the files: 9,130 input records, 25 partitions, 300 aggregate rows,
  5 regions, 60 months.
- If asked why the app does not use HDFS: the deliverable must run on a marker's machine in one
  command, without a Java installation or a Linux subsystem. The memory of the Hadoop contract is
  preserved by the mapper/reducer protocol; HDFS itself is represented by the `year=/region=`
  partition layout.
- Keep claims separate: "the app uses a local MapReduce simulation" is the only claim made here.
