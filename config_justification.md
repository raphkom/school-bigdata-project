# Configuration Justification
Some of these may not be changes I made however they are not default hadoop settings and are important to understand.

## docker-compose.yml
- **Memory Limits / Resource Allocation**: Allocates specific RAM limits to containers to prevent any container from soaking up too much RAM. I chose the limits based on my machine's total RAM as well as the level of intensity for each hadoop service to ensure stability. If removed, a runaway MapReduce task or aggressive DataNode replication could utilize all the memory, causing OOM (Out of Memory) errors.
- **Volume Mounts (Read-Only `:ro`)**: Mounts host configuration files (`.xml`, `.properties`) into the containers in read-only mode. I chose this to ensure the containerized Hadoop services will not modify the base configs, breaking the cluster on the next restart.
- **User `root`**: Runs the container processes as the root user. I chose this to guarantee that Hadoop has the necessary filesystem permissions to format the NameNode directories, create mount points, and write to the host-mapped data volumes.
- **Healthchecks & Restart Policies**: Adds `restart: unless-stopped` and `healthcheck` options to the `namenode` and `resourcemanager` services. I chose this to ensure restarts if a crash occurs and to delay dependent services (like DataNodes) from starting until the master services (Namenode and ResourceManager) has started.
- **Notebooks & Evidence Volume Mounts**: Mounts the local `./notebooks` and `./evidence` directories to `/home/user/notebooks` and `/home/user/evidence` inside the `client` container. I chose this to persistently store and read evidence and notebooks while working in the `client` container. Making evidence and notebooks easily made throughout the process.

## hdfs-site.xml
- **`dfs.replication` = 2**: Sets it so each data block has 2 replicas across data nodes. I chose 2 to satisfy the fault-tolerance requirement while balancing storage.
- **`dfs.blocksize` = 4194304 (4MB)**: Reduces the default HDFS block size from 128MB to 4MB. I chose this to ensure that even small test datasets (like `words.txt` or small CSVs) are split into multiple blocks and distributed across multiple DataNodes. Used to demonstrated fault tolerance. Though may not be optimal in a real life scenario.

## yarn-site.xml
- **`yarn.log-aggregation-enable` = true**: Instructs YARN to collect and persist application logs to HDFS (`/app-logs`) after a job finishes. I chose to enable this to facilitate debugging of `mrjob` failures in Progress Update 2.