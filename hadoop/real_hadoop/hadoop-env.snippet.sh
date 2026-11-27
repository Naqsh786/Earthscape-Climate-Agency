# EarthScape Climate Agency - environment snippet for the WSL2 single node Hadoop.
#
# This file is NOT executed by anything in the project. It is a ready-made block
# that you paste in two places:
#
#   1. the end of  $HADOOP_HOME/etc/hadoop/hadoop-env.sh   (read by start-dfs.sh
#      and by the MapReduce tasks)
#   2. the end of  ~/.bashrc                               (read by your shell)
#
# Replace both placeholders first:
#   YOUR_LINUX_USER  -> the Ubuntu user name (the output of `whoami`)
#   HADOOP_VERSION   -> the folder you unpacked, e.g. hadoop-3.3.6

export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
export HADOOP_HOME=/home/YOUR_LINUX_USER/HADOOP_VERSION

export HADOOP_CONF_DIR=$HADOOP_HOME/etc/hadoop
export HADOOP_COMMON_HOME=$HADOOP_HOME
export HADOOP_HDFS_HOME=$HADOOP_HOME
export HADOOP_MAPRED_HOME=$HADOOP_HOME
export HADOOP_YARN_HOME=$HADOOP_HOME

# bin/ gives hadoop, hdfs, yarn, mapred; sbin/ gives start-dfs.sh and stop-dfs.sh
export PATH=$HADOOP_HOME/bin:$HADOOP_HOME/sbin:$PATH

# Keep the JVMs small: the WSL2 VM is capped at a few GB on a 16 GB laptop.
export HADOOP_HEAPSIZE_MAX=1024
export HADOOP_CLIENT_OPTS="-Xmx512m $HADOOP_CLIENT_OPTS"

# start-dfs.sh refuses to run unless it knows which OS user owns each daemon.
# Needed if you run as root (the default user of a distro created by
# `wsl --import`); harmless when you run as a normal user.
export HDFS_NAMENODE_USER=$USER
export HDFS_DATANODE_USER=$USER
export HDFS_SECONDARYNAMENODE_USER=$USER
export YARN_RESOURCEMANAGER_USER=$USER
export YARN_NODEMANAGER_USER=$USER

# Java 11 must be the JDK Hadoop actually sees; a stray JAVA_HOME pointing at
# another JDK is the single most common "UnsupportedClassVersionError" cause.
