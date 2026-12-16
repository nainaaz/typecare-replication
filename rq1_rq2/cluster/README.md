# Cluster scripts (RQ1/RQ2)

These run on the COOK cluster. The sbatch files expect `shard_tiger.py` and `merge_tiger.py` in your home directory (`~`). Copy them there first.

- `setup_cluster.sh`: builds the Python 3.11 environment, installs pyright with a self-contained node, downloads data, patches `Pool()`
- `shard_tiger.py`: runs one shard (`python ~/shard_tiger.py <shard> 16`)
- `merge_tiger.py`: merges the 16 shards into `output/tiger_result.pkl`
- `rq1_array.sbatch`: Slurm job array (partition `gtx`, 4 CPUs, 16 GB, 2 hours, `--array=0-15%4`)
- `rq1_merge.sbatch`: merge, evaluate, diff against the authors' result
