# Replicating and extending TypeCare (CS 520, Fall 2026)

Team Bit by Bit: Aparajita De, Naina Singh, Niharika Elangovan, Vidhika Tiwari.

We replicate **"TypeCare: Boosting Python Type Inference Models via Context-Aware Re-Ranking and Augmentation"** by Wonseok Oh and Hakjoo Oh (ICSE 2026), using the authors' code (<https://github.com/kupl/TypeCare>, release `v1.0.2`) on the ManyTypes4Py test set (2,687 problems from 841 projects) with the **Tiger** model.

This repository holds only what we wrote or changed: scripts, patches, small result files and instructions. It does **not** contain the authors' code or the data (both are large; see "Get the code and data").

## Research questions

| RQ | Question | Paper table |
|---|---|---|
| RQ1 | Does TypeCare improve Tiger's top-1/3/5 accuracy? | Table 3 |
| RQ2 | Does it help more on hard types (parametrized, user-defined) than easy ones? | Table 6 |
| RQ3 | Is counting new type-checker errors better than discarding any guess that causes an error? | Table 8 |
| RQ4 | How much do re-ranking and adding new guesses help alone and together? | Table 7 |
| RQ5 (new) | Does TypeCare help less when a project has fewer type labels? | not in paper |
| RQ6 (new) | Does it still help with mypy instead of pyright? | not in paper |

## Main results (exact match, Tiger, 2,687 problems)

| | Top-1 | Top-3 | Top-5 |
|---|---|---|---|
| Tiger alone | 67.8% | 78.0% | 80.2% |
| + TypeCare, paper (Table 3) | 78.1% | 83.7% | 85.0% |
| + TypeCare, our rerun | 80.3% | 85.7% | 87.4% |
| Difference (ours - paper), 95% CI | +2.20 (+1.49, +2.94) | +1.97 (+1.41, +2.61) | +2.46 (+1.86, +3.05) |

Paired McNemar exact test (ours vs the authors' saved run): p = 1.8e-9 (top-1). Tiger alone is identical in both runs, so the gap comes from the TypeCare steps. A repeat run of one shard changed only 2 of 168 problems at top-1, so run-to-run noise is far smaller than the gap. We call RQ1 **qualitatively reproduced, not an exact numeric match** (our rule: match = within 1 point). The authors do not pin pyright's version, which is our leading but unproven explanation.

By type kind, top-1 (Tiger / paper / ours): elementary 88.2 / 92.0 / 92.6, parametrized 29.2 / 37.7 / 42.0, user-defined 55.3 / 78.1 / 81.7.

Raw outputs: `results/`. RQ3-RQ6 numbers: see each folder's README (`rq3_rq4/`, `rq5/`, `rq6/`).

## Environment we used

| | RQ1/RQ2 (this repo's `cluster/` scripts) | RQ3-RQ6 |
|---|---|---|
| Machine | UMass COOK cluster, Slurm, `gtx` partition, 4 CPUs per job (no GPU needed) | see each folder's README |
| Python | 3.11.13 | see each folder's README (state it exactly: 3.11 vs 3.13) |
| pyright | 1.1.414 | see each folder's README |
| Other | libcst 0.4.2 (needs the Rust compiler to build), numpy 1.26.4, scikit-learn 1.6.1 | |

Report the exact versions for every result in the paper. They differ between runs and may explain the gap to the paper.

## Get the code and data

```bash
# 1. Authors' code, pinned to the release we used
git clone https://github.com/kupl/TypeCare.git ~/TypeCare
cd ~/TypeCare && git checkout v1.0.2

# 2. TypeT5 (imported by TypeCare)
git clone https://github.com/utopia-group/TypeT5.git ~/TypeT5

# 3. Authors' saved outputs (Tiger top-10 guesses, pyright results, pickles)
wget https://github.com/kupl/TypeCare/releases/download/v1.0.2/pre_computed.tar.zst
tar --zstd -xf pre_computed.tar.zst        # about 1.4 GB unpacked
cp -r output output_authors                # keep the authors' pickles for comparison

# 4. ManyTypes4Py dataset (7.2 GB) from Hugging Face: marinelay/TypeCare-Datasets
hf download marinelay/TypeCare-Datasets ManyTypes4Py.tar.zst --repo-type dataset --local-dir .
tar --zstd -xf ManyTypes4Py.tar.zst
```

Disk: about 25 GB. Delete the `.tar.zst` archives after unpacking.

## Install (Linux / cluster)

```bash
# Python 3.11 environment (TypeCare breaks on 3.13: libcst 0.4.2 does not build)
uv venv --python 3.11 venv && source venv/bin/activate
grep -v -E "^(torchaudio|torchvision|triton|torchelastic|cmake|ninja|lintrunner|python-etcd)" requirements.txt > /tmp/req.txt
uv pip install -r /tmp/req.txt libcst==0.4.2 pyright     # needs Rust (rustup) to build libcst
uv pip install --no-deps -e ~/TypeT5

# pyright's bundled node needs libatomic.so.1, missing on the cluster: use a self-contained node
uv pip install nodejs-wheel-binaries
export PATH="$VIRTUAL_ENV/lib/python3.11/site-packages/nodejs_wheel/bin:$PATH"
export PYRIGHT_PYTHON_GLOBAL_NODE=1
pyright --version

# After the first run has downloaded the tokenizer, work offline
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1

# Our one change for RQ1/RQ2 (cap the process pool at the CPUs Slurm gives us)
bash /path/to/this/repo/patches/apply_patches.sh
```

`cluster/setup_cluster.sh` automates all of this inside an `srun` session.

## Reproduce RQ1 and RQ2

The cluster allows 2 hours per job, so we split the 2,687 problems into 16 shards (about 168 problems each, whole projects kept together).

```bash
# on the cluster: copy the scripts from cluster/ to your home directory (~), then
mkdir -p ~/TypeCare/logs && cd ~/TypeCare
JOB=$(sbatch --parsable ~/rq1_array.sbatch)                  # 16 shard jobs, 4 at a time, about 5-8 min each
sbatch --dependency=afterok:$JOB ~/rq1_merge.sbatch          # runs after all shards succeed
# when logs/DONE exists:
python /path/to/this/repo/analysis/compare_rq1.py output_authors/tiger_result.pkl output/tiger_result.pkl
```

- `cluster/shard_tiger.py` runs `TigerAnalysis.get_after_solutions()` on one shard (whole projects, balanced by size) and pickles it to `output/tiger_shardN.pkl`.
- `cluster/rq1_merge.sbatch` records versions (`logs/versions.txt`), evaluates the authors' saved result (`python -m analysis.run --evaluate` -> `logs/eval_authors.txt`), merges our shards with `cluster/merge_tiger.py`, evaluates again (`logs/eval_ours.txt`) and diffs the two (`logs/diff.txt`).
- Our evaluation output, Table 3 and Table 6 style, is in `results/rq1_rq2_tables_summary.txt`.
- `analysis/compare_rq1.py` pairs every problem with the authors' saved result and prints top-1/3/5 differences, bootstrap 95% CIs and McNemar p-values (`results/rq1_paired_comparison.txt`).
- Repeat-run check (one shard run twice): `results/rq1_repeat_run_shard0.txt`.
- The sbatch files request `--gres=gpu:1` on the `gtx` partition because that is the partition we had; TypeCare itself is CPU-only. Remove that line if you have a CPU partition.

Expected runtime: about 35 minutes on the cluster (about 7 hours on a laptop).

## RQ3 to RQ6

Each owner documents their exact commands, the files they change in the authors' code (as `.patch` files), where the outputs are written and which table or figure each one produces in `rq3_rq4/README.md`, `rq5/README.md` and `rq6/README.md`. Short descriptions:

- **RQ3**: same pipeline run twice, with the authors' default error counting and with strict rejection (the code's own `STATIC_CLASSIFICATION` switch).
- **RQ4**: four configurations (Tiger alone, re-ranking only, augmentation only, full TypeCare).
- **RQ5**: hide 0, 25, 50, 75, 100% of a project's type labels from TypeCare (SHA-256 of `seed:ID` picks which labels; seeds 1, 2, 3; env variables `TYPECARE_HIDE_PERCENT` and `TYPECARE_HIDE_SEED`); 11 runs.
- **RQ6**: pyright replaced by mypy through a converter to pyright's output format.

## Known issues and lessons

- The authors' repository does not pin package versions; mismatched `tokenizers`, `huggingface_hub` and `scikit-learn` break it (`scikit-learn==1.6.1` is required for the trained models).
- Outputs are Python pickles that only load with matching code and Python version.
- The pyright step cannot resume if interrupted; RQ5 made it skip finished files.
- The result path is fixed in `config.py`; concurrent runs overwrite each other unless the path includes the setting (RQ5 changed this).
- The pipeline is not perfectly deterministic (small run-to-run changes, see above).
- The paper is internally inconsistent in two places (Tiger+TypeCare top-1 is 75.8% in the introduction and 78.1% in Table 3; the biggest gain is 40.1% vs 41.2%). We compare against Table 3.

## Contributions

See `CONTRIBUTIONS.md` (also included as an appendix of the report).
