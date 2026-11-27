# Running the same MapReduce job on a real single node Hadoop (WSL2)

> **STATUS: not executed — optional appendix only.** By final decision (mentor review) the project
> ships the working local Hadoop Streaming simulation and no real Hadoop/WSL2 run was performed.
> Nothing in this folder is part of the delivered result; it is kept so the setup is reproducible
> if the same mapper/reducer is ever run on real hardware. Do not describe it as evidence.

Purpose: run the **existing** `hadoop/mapper.py` and `hadoop/reducer.py`, unchanged, on a
real HDFS + Hadoop MapReduce installation, for a demo and as project evidence. This is a
**separate proof of concept**. The application keeps using the local simulation
(`hadoop/run_mapreduce.py`), because that is what makes the app runnable on any machine
without a cluster.

Nothing in this folder is imported by the app. Nothing here modifies the pipeline, the
backend, the frontend, `mapper.py` or `reducer.py`.

> **Rule for this exercise:** if the same command fails twice with the same error, stop and
> write down the error. Do not keep trying variants. The local simulation already works and
> is the fallback.

---

## 0. Facts about our own data (checked, with citations)

| Fact | Value | Where |
| --- | --- | --- |
| Mapper input columns | `date,region,temperature,rainfall,co2` (a 6th `year` column is ignored) | `hadoop/mapper.py:18-24` |
| Header handling | a line whose first field is `date` or `timestamp` is skipped | `hadoop/mapper.py:15-16` |
| Emitted key | `region#YYYY-MM`, then a TAB, then `temp,rain,co2,1` | `hadoop/mapper.py:40` |
| Reducer assumes sorted keys | yes, it groups with a single running `current_key` | `hadoop/reducer.py:41`, `:48-63` |
| Reducer output columns | `region,year_month,avg_temp,min_temp,max_temp,total_rain,avg_rain,avg_co2,record_count` | `hadoop/reducer.py:17` (header), `:54`, `:71` |
| Baseline file | `data/aggregates.csv`, 301 lines = 1 header + 300 rows | verified by reading the file |
| Partitions | 25 files under `hadoop/hdfs_storage/year=*/region=*/data.csv`, 9,130 data rows | verified by reading the files |
| Partition header | `date,region,temperature,rainfall,co2,year` | verified by reading a partition |
| Data line endings | CRLF (e.g. 366 line breaks in `year=2021/region=Balochistan/data.csv`) | verified by counting bytes |
| Script line endings | CRLF in all four scripts, no shebang in `mapper.py` / `reducer.py` | verified by counting bytes |

Consequence: the 9,130 rows in HDFS and the 9,130 rows in `data/clean_data.csv` are the same
records, so the Hadoop run must produce the **same 300 aggregate rows**.

---

## 1. Time box and decision gate (3 hours total)

Active work is roughly 70-100 minutes. The gate exists because a broken WSL2 or JDK eats the
whole evening.

| Checkpoint | Must be true | If it is not |
| --- | --- | --- |
| **45 min** | Ubuntu (moved to D:) has `java -version` = 11, `python3 --version` works, and `~/hadoop-3.3.6/bin/hadoop version` prints `Hadoop 3.3.6` | Stop installing Hadoop. Fix only the OS layer (WSL2 not starting, apt failing, JDK missing) for at most 15 more minutes. After 60 min, abandon the real run, keep the local simulation, and use wording (B) in `docs/hadoop_documentation_wording.md`. |
| **90 min** | `jps` shows `NameNode`, `DataNode`, `SecondaryNameNode`; `hdfs dfsadmin -report` shows 1 live DataNode; `http://localhost:9870` loads; `ssh localhost` works without a password | If the DataNode will not register, do not debug past 90 min: capture what you have (UI screenshot, `jps`, the error) and finish with the local simulation as the deliverable. A half-started cluster is not evidence. |
| **180 min (end)** | Job finished, `hadoop/real_hadoop/output/hadoop_output.csv` has 300 data rows, `compare_output.py` prints PASS, all screenshots in `docs/real_hadoop_evidence_checklist.md` captured | If the job fails but the cluster is healthy, keep the job log and report "HDFS verified, Streaming job not completed". Never describe an unfinished job as a successful Hadoop run. |

Hard stop points: **45 / 90 / 180 minutes**. Write the elapsed time down at each checkpoint;
your own report must not claim more than the screenshots prove.

---

## 2. Before you start (5 min)

1. Free space on `D:`: WSL2 plus JDK plus Hadoop needs about 12-15 GB. The virtual disk is
   created under the folder you import into, so it lands on `D:`.
2. Task Manager -> Performance -> CPU: **Virtualization: Enabled**. If it says Disabled,
   WSL2 cannot work and step 3 is where you would find out - check now.
3. Close BlueStacks before starting Hadoop (see pitfalls).
4. Do not run the app, the API, the live feed or `run_pipeline.py` during the demo. This folder
   is independent of them.
5. Every WSL command below runs **inside Ubuntu**, unless it is marked `PowerShell`.
   Windows paths appear as `/mnt/d/...` inside WSL.

---

## 3. Step 1 - enable WSL2 (15 min + one restart)

**Checkpoint:** `wsl -l -v` lists a distro with `VERSION 2`.

`PowerShell` **as Administrator**:

```powershell
dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart
dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart
```

**Restart Windows now.** WSL2 does not work before this restart; this is the most common
"it installed but nothing runs" cause.

After the restart, in `PowerShell`:

```powershell
wsl --set-default-version 2
wsl --update
wsl --install -d Ubuntu
```

Ubuntu asks for a UNIX user name and password. Remember the user name - it replaces
`YOUR_LINUX_USER` everywhere below.

**If it fails**

- `WslRegisterDistribution failed` / `WSL 2 requires an update to its kernel component`:
  install the kernel update from Microsoft's official page <https://aka.ms/wsl2kernel>, then
  `wsl --update` again.
- `wsl --install` unknown command (older Windows 10 build): install "Ubuntu" from the
  Microsoft Store instead. The Store uses 443, so the network policy allows it.
- `0x80370102` / "Virtual machine could not be started": virtualization is disabled in BIOS or
  another hypervisor owns it. Stop here - this cannot be fixed inside 3 hours.
- Store download blocked: `wsl --install -d Ubuntu` also uses 443; if both are blocked, the
  real-Hadoop route is closed for today. Use wording (B).

---

## 4. Step 2 - move Ubuntu to D: (10-20 min)

`C:` is nearly full, so the distro must live on `D:`. Export, import under a new name, verify,
and only then remove the original.

`PowerShell`:

```powershell
wsl --shutdown
mkdir D:\wsl
wsl --export Ubuntu D:\wsl\ubuntu-backup.tar
wsl --import UbuntuHadoop D:\wsl\ubuntu D:\wsl\ubuntu-backup.tar --version 2
wsl -l -v
```

The new distro is called `UbuntuHadoop` and its virtual disk is
`D:\wsl\ubuntu\ext4.vhdx`. `wsl --import` always starts as **root**, so restore your normal
user:

```powershell
wsl -d UbuntuHadoop -u root -- getent passwd 1000
```

That prints a line ending in your user name (from step 1) and `/home/<user>`. Use it here:

```powershell
wsl -d UbuntuHadoop -u root -- bash -c "printf '[user]\ndefault=YOUR_LINUX_USER\n' > /etc/wsl.conf"
wsl --shutdown
wsl --set-default UbuntuHadoop
wsl -d UbuntuHadoop -- whoami
```

**Checkpoint:** `whoami` prints your user name, `pwd` is `/home/<user>`, and
`df -h /` shows the size of the disk on `D:`.

Then free `C:` **only after** the new distro demonstrably works:

```powershell
wsl --unregister Ubuntu
Remove-Item D:\wsl\ubuntu-backup.tar
```

**If it fails**

- `wsl --export` says the distro is in use: run `wsl --shutdown` first (this closes every WSL
  window, including any you opened).
- `wsl --import` fails with "The specified path is not valid": the target folder must exist
  and the `.tar` path must be absolute with backslashes, as written above.
- `wsl --unregister Ubuntu` deletes that distro and its files permanently. If
  `wsl -d UbuntuHadoop -- whoami` did not work yet, **do not run it**.
- If you would rather run as root and skip `/etc/wsl.conf`, that is fine for Hadoop because
  `hadoop-env.snippet.sh` exports `HDFS_*_USER`; but the HDFS data directories then belong to
  root and every later `hdfs dfs` command must also run as root, so a normal user is simpler.

---

## 5. Step 3 - install the OS packages (5-10 min)

Inside Ubuntu:

```bash
sudo apt update
sudo apt install -y openjdk-11-jdk openssh-server python3
java -version
python3 --version
ls /usr/lib/jvm
```

**Checkpoint:** `java -version` prints `openjdk version "11...`, `python3 --version` prints
`Python 3.10...` (or newer), and `ls /usr/lib/jvm` contains `java-11-openjdk-amd64`.

**If it fails**

- `openjdk-11-jdk` has no installation candidate: use `sudo apt install -y openjdk-8-jdk` and
  set `JAVA_HOME` to `/usr/lib/jvm/java-8-openjdk-amd64`. Hadoop 3.3.x supports Java 8 and 11.
  Do **not** use Java 17+ with Hadoop 3.3.x; it is not supported and fails in subtle ways.
- `apt update` cannot reach the archive: the network allows only 80 and 443, and the Ubuntu
  archive is on 80/443, so a failure here means DNS or a proxy, not the port policy. Check
  `ping -c1 archive.ubuntu.com`.

---

## 6. Step 4 - download Hadoop 3.3.6 (5-20 min, 696 MB)

Inside Ubuntu, in your home directory:

```bash
cd ~
curl -fLO https://downloads.apache.org/hadoop/common/hadoop-3.3.6/hadoop-3.3.6.tar.gz
curl -fLO https://downloads.apache.org/hadoop/common/hadoop-3.3.6/hadoop-3.3.6.tar.gz.sha512
ls -lh hadoop-3.3.6.tar.gz
```

Compare the two hashes by eye (Apache's `.sha512` file is not in `sha512sum -c` format, so do
not pipe it into `sha512sum -c`):

```bash
sha512sum hadoop-3.3.6.tar.gz
cat hadoop-3.3.6.tar.gz.sha512
```

Unpack:

```bash
tar -xzf hadoop-3.3.6.tar.gz
~/hadoop-3.3.6/bin/hadoop version
```

**Checkpoint:** the last command prints `Hadoop 3.3.6` and a `Java version` line. (It may warn
that `JAVA_HOME` is not set - the version line still proves the unpack worked.)

**If it fails**

- Download stops or 404: use the mirror
  `https://dlcdn.apache.org/hadoop/common/hadoop-3.3.6/hadoop-3.3.6.tar.gz`, or the archive
  `https://archive.apache.org/dist/hadoop/common/hadoop-3.3.6/hadoop-3.3.6.tar.gz`.
- `hadoop version` prints `JAVA_HOME is not set`: expected before step 5.
- `no space left on device`: the distro disk on `D:` did not get the space you expected; check
  `df -h /` and free space on `D:`.

---

## 7. Step 5 - environment variables (5 min)

Copy the prepared snippet into both places where Hadoop reads its environment.

```bash
# 1) append to ~/.bashrc (your shell)
cat /mnt/d/coding/earthscape-eproject/hadoop/real_hadoop/hadoop-env.snippet.sh >> ~/.bashrc

# 2) append to hadoop-env.sh (read by start-dfs.sh and by the tasks)
cat /mnt/d/coding/earthscape-eproject/hadoop/real_hadoop/hadoop-env.snippet.sh \
  >> ~/hadoop-3.3.6/etc/hadoop/hadoop-env.sh

# 3) fill in the placeholders
sed -i "s/YOUR_LINUX_USER/$USER/g; s/HADOOP_VERSION/hadoop-3.3.6/g" ~/.bashrc
sed -i "s/YOUR_LINUX_USER/$USER/g; s/HADOOP_VERSION/hadoop-3.3.6/g" \
  ~/hadoop-3.3.6/etc/hadoop/hadoop-env.sh

source ~/.bashrc
echo "$JAVA_HOME"
hadoop version
```

**Checkpoint:** `echo $JAVA_HOME` prints `/usr/lib/jvm/java-11-openjdk-amd64` and
`hadoop version` prints `Hadoop 3.3.6` with `Java version 11`.

**If it fails**

- `hadoop: command not found`: `source ~/.bashrc` did not run in this shell, or the `PATH`
  line was appended after `return` early in `.bashrc`. Check with `echo $PATH | tr ':' '\n' | grep hadoop`.
- `UnsupportedClassVersionError`: `JAVA_HOME` points at the wrong JDK. Fix it in **both**
  files; `hadoop-env.sh` overrides the shell value for the daemons.

---

## 8. Step 6 - HDFS configuration (10 min)

```bash
mkdir -p ~/hadoop-data/{tmp,namenode,datanode,namesecondary}

cp /mnt/d/coding/earthscape-eproject/hadoop/real_hadoop/core-site.xml \
   ~/hadoop-3.3.6/etc/hadoop/core-site.xml
cp /mnt/d/coding/earthscape-eproject/hadoop/real_hadoop/hdfs-site.xml \
   ~/hadoop-3.3.6/etc/hadoop/hdfs-site.xml

sed -i "s/YOUR_LINUX_USER/$USER/g" ~/hadoop-3.3.6/etc/hadoop/core-site.xml
sed -i "s/YOUR_LINUX_USER/$USER/g" ~/hadoop-3.3.6/etc/hadoop/hdfs-site.xml

hdfs getconf -confKey fs.defaultFS
hdfs getconf -confKey dfs.replication
```

**Checkpoint:** prints `hdfs://localhost:9000` and `1`.

Deliberately **no** `mapred-site.xml` is created. Without it Hadoop's
`mapreduce.framework.name` keeps its default value `local`, which means the job runs through
Hadoop's own `LocalJobRunner`: real HDFS input, real map and reduce phases, real sort, all in
one JVM, no YARN daemons. That is the fastest reliable option in 3 hours. If you later add
YARN (optional, step 13) the same job runs unchanged, and the report wording must then say
YARN instead of LocalJobRunner - see `docs/hadoop_documentation_wording.md`.

**If it fails**

- `hdfs getconf` returns nothing: `HADOOP_CONF_DIR` is not set, or the XML is not valid. Verify
  with `python3 -c "import xml.dom.minidom,sys;xml.dom.minidom.parse('/home/$USER/hadoop-3.3.6/etc/hadoop/core-site.xml')"`.

---

## 9. Step 7 - passwordless ssh to localhost (5 min)

Hadoop's start script uses ssh even on one machine.

```bash
sudo service ssh start
ssh-keygen -t rsa -N "" -f ~/.ssh/id_rsa
cat ~/.ssh/id_rsa.pub >> ~/.ssh/authorized_keys
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys
ssh -o StrictHostKeyChecking=no localhost 'echo ssh-ok'
```

**Checkpoint:** prints `ssh-ok` with no password prompt.

**If it fails**

- `ssh: connect to host localhost port 22: Connection refused`: the daemon is not running:
  `sudo service ssh start`, then `sudo service ssh status`.
- It still asks for a password: `authorized_keys` has the wrong permissions (600) or the wrong
  key. Re-run the `cat` line and check `ls -l ~/.ssh/authorized_keys`.
- `start-dfs.sh` later says "ssh: command not found": `sudo apt install -y openssh-client`.
- WSL has no systemd by default, so `sudo service ssh start` must be repeated after
  `wsl --shutdown`. `start-dfs.sh` is the command that matters for HDFS.

---

## 10. Step 8 - format the NameNode and start HDFS (10 min)

Format **once**. Formatting again on a live cluster destroys the metadata.

```bash
hdfs namenode -format
start-dfs.sh
jps
```

**Checkpoint:** `jps` lists `NameNode`, `DataNode`, `SecondaryNameNode` and `Jps`. Then:

```bash
hdfs dfsadmin -report
```

must show `Live datanodes (1)`. Open <http://localhost:9870> in the Windows browser and confirm
the "Overview" page shows 1 live DataNode.

**If it fails**

- `jps` shows NameNode but no DataNode: read `~/hadoop-3.3.6/logs/hadoop-*-datanode-*.log`.
  The usual cause in WSL2 is the hostname check, which `hdfs-site.xml` already disables; the
  next cause is a permission problem on `~/hadoop-data` (`ls -ld ~/hadoop-data/datanode`).
- `Safe mode is ON` and stays on with 0 live DataNodes: the DataNode never registered, so the
  cluster cannot leave safe mode. Fix the DataNode, do not "leave" safe mode by hand.
- `localhost:9000: Connection refused` from `hdfs dfs`: `start-dfs.sh` did not finish. Check
  `jps` again; the NameNode log is under `~/hadoop-3.3.6/logs/`.
- Port in use: `ss -ltnp | grep -E '9000|9870'`. If another process owns 9000, change
  `fs.defaultFS` in `core-site.xml` (e.g. to 9001) and change `dfs.namenode.http-address` if
  9870 is taken, then restart with `stop-dfs.sh; start-dfs.sh`.
- `Permission denied (publickey)` from `start-dfs.sh`: step 7 was not completed for the user
  actually running the script.

---

## 11. Step 9 - copy our partitions into HDFS (2 min)

```bash
hdfs dfs -mkdir -p /climate/input
hdfs dfs -put /mnt/d/coding/earthscape-eproject/hadoop/hdfs_storage/year=* /climate/input/
hdfs dfs -ls -R /climate/input | head -30
hdfs dfs -ls -R /climate/input | grep -c data.csv
```

**Checkpoint:** the count is `25`, and `hdfs dfs -du -s -h /climate/input` reports the same
order of magnitude as the 380 KB of local files (block overhead makes it slightly larger).

**If it fails**

- `Permission denied` while reading `/mnt/d`: the drive is mounted read-only for that user.
  Check `ls -l /mnt/d/coding/earthscape-eproject/hadoop/hdfs_storage`; if reading is blocked,
  copy the folder into the Linux home first:
  `cp -r /mnt/d/coding/earthscape-eproject/hadoop/hdfs_storage ~/hdfs_storage` and adjust the
  path. `chmod` on `/mnt/d` does nothing - it is a Windows mount.
- `put: unexpected URISyntaxError` on `year=*`: the glob was not expanded by bash. Run it from
  bash (not `sh`) or list the five directories explicitly.

---

## 12. Step 10 - run the Streaming job (2-5 min)

The prepared script does the whole job: checks HDFS, re-puts the partitions, clears the old
output, runs Streaming with **one reducer**, saves the output and counts rows.

```bash
bash /mnt/d/coding/earthscape-eproject/hadoop/real_hadoop/run_on_hadoop.sh
```

Expected end of output:

```
part files  : 1
header lines: 1 (expected 1 - one reducer)
data rows   : 300 (expected 300)
OK
```

Equivalent manual command, if you want to show it in the viva:

```bash
hdfs dfs -rm -r -f /climate/output
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-3.3.6.jar \
  -D mapreduce.job.reduces=1 \
  -files /mnt/d/coding/earthscape-eproject/hadoop/mapper.py,/mnt/d/coding/earthscape-eproject/hadoop/reducer.py \
  -mapper "python3 mapper.py" \
  -reducer "python3 reducer.py" \
  -input /climate/input \
  -output /climate/output
```

Why `-D mapreduce.job.reduces=1` is mandatory here: `reducer.py:17` prints the CSV header every
time the reducer starts, so more than one reducer would add extra header lines and split the
300 rows across several part files.

**Checkpoint:** the job ends with `Job job_local... completed successfully` (local mode) or
`completed successfully` with an `application_...` id (YARN), and the counters show
`Map input records = 9,155` (9,130 data rows + 25 headers) and `Reduce output records = 301`
(300 aggregates + 1 header line printed by the reducer).

**If it fails**

- `PipeMapRed.waitOutputThreads(): subprocess failed with code 1`: python3 is not visible to the
  task, or the script path is wrong. Reproduce the mapper by hand:
  `head -3 /mnt/d/coding/earthscape-eproject/hadoop/hdfs_storage/year=2021/region=Punjab/data.csv | python3 /mnt/d/coding/earthscape-eproject/hadoop/mapper.py`.
- `Output directory already exists`: the script removes it; if you ran the manual command, run
  the `hdfs dfs -rm -r -f /climate/output` line first.
- `FileNotFoundError: mapper.py`: `-files` must be a comma-separated list of local paths, and
  the mapper command is `python3 mapper.py` (relative name), not a full path. If file
  localization still fails in local mode, drop `-files` and give the absolute path in the
  command - it exists on this one machine:
  `-mapper "python3 /mnt/d/coding/earthscape-eproject/hadoop/mapper.py"`
  (same for `-reducer`). Note this in the evidence, because it is local-mode only.
- Job hangs at `map 0% reduce 0%`: look at the `jps` output and the task log; in local mode the
  error is printed in the `hadoop jar` output, in YARN mode use the ResourceManager UI.

---

## 13. Step 11 - fetch the output and compare (2 min)

The script already saved the output to `hadoop/real_hadoop/output/hadoop_output.csv`. Compare
it with the local baseline:

```bash
cd /mnt/d/coding/earthscape-eproject
python3 hadoop/real_hadoop/compare_output.py
```

Or on Windows, from the project folder, with the project's own interpreter:

```
.venv\Scripts\python.exe hadoop\real_hadoop\compare_output.py
```

**Checkpoint:** the last line is `PASS`, with `hadoop rows : 300`, `baseline rows : 300`,
`matched keys : 300` and every `max |delta|` at `0.0000`.

**If it fails**

- `MISMATCH` and rows = 301: the header was counted or duplicated - check `header lines` in the
  job output.
- `keys only in hadoop output`: the partitions in HDFS are stale. Re-run step 9 with `-f` and
  rerun the job.
- Values differ slightly in the 2nd decimal: expected tolerance is 0.01, so a real failure here
  means different input, not floating point.

---

## 14. Step 12 - stop the cluster (1 min)

```bash
hdfs dfsadmin -safemode enter
hdfs dfsadmin -saveNamespace
stop-dfs.sh
jps
```

**Checkpoint:** `jps` shows only `Jps`. Closing the Ubuntu window does not stop the daemons; if
you want to shut WSL down completely, run `wsl --shutdown` in PowerShell.

---

## 15. Optional (only if you have time left) - run it through YARN

Not needed for the deliverable. It changes what you may claim: with YARN the evidence shows a
ResourceManager and an `application_...` id.

```bash
start-yarn.sh
jps            # ResourceManager, NodeManager must appear
```

Add `yarn-site.xml` with `yarn.nodemanager.resource.memory-mb` = 2048 and
`yarn.scheduler.maximum-allocation-mb` = 2048, plus a `mapred-site.xml` containing
`mapreduce.framework.name` = `yarn` and `yarn.app.mapreduce.am.env` /
`mapreduce.map.env` / `mapreduce.reduce.env` = `HADOOP_MAPRED_HOME=$HADOOP_HOME`, then rerun
step 10. Stop with `stop-yarn.sh` before `stop-dfs.sh`.

---

## 16. Known pitfalls (all of them, with the fix)

| Pitfall | Symptom | Fix |
| --- | --- | --- |
| **Restart missing** | `wsl --install` succeeds, `wsl -l -v` shows VERSION 1 or nothing starts | Restart Windows after the two `dism` commands, then `wsl --set-default-version 2` |
| **BlueStacks / Hyper-V** | BlueStacks will not boot after enabling WSL2, or WSL2 refuses to start because a hypervisor is already active | Both use Hyper-V. Enabling `VirtualMachinePlatform` can stop an older BlueStacks build. Do not run both at once; if BlueStacks must work during the demo, enable WSL2 only after you no longer need it |
| **CRLF line endings** | `bad interpreter: /usr/bin/env: 'python3\r'`, or `\r` inside the last field | Our `mapper.py`/`reducer.py` have **no shebang** (`hadoop/mapper.py:1`, `hadoop/reducer.py:1`), so they are invoked as `python3 mapper.py` and Python accepts CRLF source. `run_on_hadoop.sh` additionally stages LF copies. Never `chmod +x` them and run them directly |
| **python3 not found in the task** | `subprocess failed with code 127` | `which python3` inside WSL, and if needed use the absolute path in `-mapper` / `-reducer` |
| **JAVA_HOME not set** | `JAVA_HOME is not set`, `hadoop: JAVA_HOME is incorrectly set`, `UnsupportedClassVersionError` | Set it in **both** `~/.bashrc` and `$HADOOP_HOME/etc/hadoop/hadoop-env.sh`, then `source ~/.bashrc`; use Java 11 |
| **ssh service not running** | `start-dfs.sh` prints `Permission denied (publickey)` or `Connection refused` | `sudo service ssh start`, keys in `~/.ssh/authorized_keys` with mode 600, `ssh localhost` must work first. Repeat after `wsl --shutdown` |
| **Permission denied on /mnt/d** | `put:`/`Permission denied` while reading the Windows drive | `/mnt/d` is a Windows mount: it is fine for reading, wrong for HDFS data directories. Copy inputs to `~` if reading is blocked; keep `hadoop.tmp.dir` and the DataNode dir in `/home/<user>` |
| **Safe mode** | `Cannot create directory. Name node is in safe mode` | Wait for `hdfs dfsadmin -safemode get` to return OFF (the script waits 90s). Safe mode clears only when a DataNode is live - fix the DataNode, do not force it off |
| **Port 9000 in use** | NameNode will not bind, `Connection refused` from `hdfs dfs` | `ss -ltnp \| grep 9000`; change `fs.defaultFS` port and restart the cluster |
| **Port 9870 in use** | UI unreachable or another app answers | `ss -ltnp \| grep 9870`; change `dfs.namenode.http-address` |
| **Formatting twice** | `NameNode is not formatted` vs. an empty cluster with lost files | Format once. To start over: `stop-dfs.sh`, `rm -rf ~/hadoop-data/*`, `hdfs namenode -format` |
| **HDFS data dir on /mnt/d** | DataNode dies with permission/append errors | Always use `/home/<user>/hadoop-data` |
| **WSL memory** | Windows becomes unresponsive | Optional: `C:\Users\<you>\.wslconfig` with `[wsl2]` `memory=6GB` and `swap=2GB`, then `wsl --shutdown` |

---

## 17. Compatibility notes for the two scripts (short version)

Both scripts run under `-mapper "python3 mapper.py"` / `-reducer "python3 reducer.py"` **without
any source change**:

- the header row of each partition (`date,region,temperature,rainfall,co2,year`) is skipped by
  `hadoop/mapper.py:15-16`, so the 25 headers never reach the reducer;
- CRLF data is harmless because every field is stripped (`hadoop/mapper.py:9`, `:20-24`);
- the reducer's grouping works only on sorted keys, which Hadoop guarantees per reducer
  (`hadoop/reducer.py:41`), exactly like the local sort in `hadoop/run_mapreduce.py:58`;
- the only job-side requirements are `-files` (to ship the scripts) and
  `-D mapreduce.job.reduces=1` (one header line, one part file).

Two byte-level differences from the local run, both handled by `compare_output.py`:

1. Hadoop Streaming appends the key/value separator (a TAB) to every output line, because the
   reducer prints a whole CSV line as its key with an empty value.
2. `data/aggregates.csv` ends its lines with `\r\r\n` (Windows text mode in
   `hadoop/run_mapreduce.py:77`), not `\n`.

---

## 18. What not to touch

- Do not edit `hadoop/mapper.py`, `hadoop/reducer.py`, `hadoop/run_mapreduce.py` or
  `hadoop/partition_hdfs.py` for this exercise. If a change is genuinely needed, it belongs in
  the report as a proposal, not in the submitted code.
- Do not change `data/aggregates.csv`; it is the application's real input.
- Do not add Hadoop to `requirements.txt` or the launcher. The app must keep working on a
  machine without Hadoop.
