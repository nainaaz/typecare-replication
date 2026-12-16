# RQ1 and RQ2: does TypeCare improve Tiger, and more on hard types?

Owner: Naina Singh. Replicates the paper's Table 3 (RQ1) and Table 6 (RQ2) with the authors' code (release v1.0.2) on all 2,687 ManyTypes4Py test problems. Set up the authors' code, data and environment first with the top-level `README.md` ("Get the code and data", "Install").

| Folder / file | What it is |
|---|---|
| `cluster/` | the five scripts we run on COOK (setup, shard runner, merge, two Slurm files) and a short README |
| `analysis/compare_rq1.py` | pairs every problem with the authors' saved result; prints top-1/3/5 differences, bootstrap 95% CIs and McNemar p-values |
| `apply_patches.sh` | our one change to the authors' code for these runs: caps the process pool at the CPUs Slurm gives each job |
| `results/` | `rq1_rq2_tables_summary.txt` (our Table 3 and Table 6), `rq1_paired_comparison.txt` (paired tests, Table 1 and Table 3 of the report), `rq1_vs_authors_diff.txt`, `rq1_repeat_run_shard0.txt` (noise check) |

Report mapping: Table 1 (RQ1 accuracy and differences) and Table 3 (RQ2 by type kind) come from `results/rq1_rq2_tables_summary.txt` and `results/rq1_paired_comparison.txt`.

## How to reproduce

The cluster allows 2 hours per job, so we split the 2,687 problems into 16 shards (about 168 problems each, whole projects kept together).

```bash
# on the cluster: copy the scripts from rq1_rq2/cluster/ to your home directory (~), then
mkdir -p ~/TypeCare/logs && cd ~/TypeCare
JOB=$(sbatch --parsable ~/rq1_array.sbatch)                  # 16 shard jobs, 4 at a time, about 5-8 min each
sbatch --dependency=afterok:$JOB ~/rq1_merge.sbatch          # runs after all shards succeed
# when logs/DONE exists:
python /path/to/this/repo/rq1_rq2/analysis/compare_rq1.py output_authors/tiger_result.pkl output/tiger_result.pkl
```

- `cluster/shard_tiger.py` runs `TigerAnalysis.get_after_solutions()` on one shard (whole projects, balanced by size) and pickles it to `output/tiger_shardN.pkl`.
- `cluster/rq1_merge.sbatch` records versions (`logs/versions.txt`), evaluates the authors' saved result (`python -m analysis.run --evaluate` -> `logs/eval_authors.txt`), merges our shards with `cluster/merge_tiger.py`, evaluates again (`logs/eval_ours.txt`) and diffs the two (`logs/diff.txt`).
- Our evaluation output, Table 3 and Table 6 style, is in `results/rq1_rq2_tables_summary.txt`.
- `analysis/compare_rq1.py` pairs every problem with the authors' saved result and prints top-1/3/5 differences, bootstrap 95% CIs and McNemar p-values (`results/rq1_paired_comparison.txt`).
- Repeat-run check (one shard run twice): `results/rq1_repeat_run_shard0.txt`.
- The sbatch files request `--gres=gpu:1` on the `gtx` partition because that is the partition we had; TypeCare itself is CPU-only. Remove that line if you have a CPU partition.

Expected runtime: about 35 minutes on the cluster (about 7 hours on a laptop).
