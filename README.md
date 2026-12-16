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

Paired McNemar exact test (ours vs the authors' saved run): p = 1.8e-9 (top-1). Tiger alone is identical in both runs, so the gap comes from the TypeCare steps. A repeat run of one shard changed only 2 of 168 problems at top-1, so run-to-run noise is far smaller than the gap. We call RQ1 **qualitatively reproduced, not an exact numeric match** (our rule: match = within 1 point). RQ3/RQ4 tested the possible causes (`rq3_rq4/README.md`, section "Why full TypeCare is 80.3, not 78.1"): the pyright version does not matter (1.1.390 and 1.1.414 both give 80.2%), 289 leftover `<file>_<k>.py` copies in the released dataset explain about 0.9 points, and the rest is most likely because the authors' saved outputs came from slightly different code than release v1.0.2 (not proven).

By type kind, top-1 (Tiger / paper / ours): elementary 88.2 / 92.0 / 92.6, parametrized 29.2 / 37.7 / 42.0, user-defined 55.3 / 78.1 / 81.7.

Raw outputs: `results/`. RQ3-RQ6 numbers: see each folder's README (`rq3_rq4/`, `rq5/`, `rq6/`).

## Environment we used

| | RQ1/RQ2 (`cluster/`) | RQ3/RQ4 (`rq3_rq4/`) | RQ5 (`rq5/`) | RQ6 (`rq6/`) |
|---|---|---|---|---|
| Machine | COOK, Slurm `gtx`, 4 CPUs per job | COOK, 4 CPUs per job | COOK, 8 CPUs, 1 GPU per run | Google Colab (COOK was down) |
| Python | 3.11.13 | 3.11.13 | 3.13 | see `rq6/README.md` (the notebook builds a Python 3.10 environment) |
| pyright | 1.1.414 | 1.1.390 (the version in the authors' saved outputs) and 1.1.414 | 1.1.414 | not used (mypy); comparison numbers come from RQ1 |
| Other | libcst 0.4.2, numpy 1.26.4, scikit-learn 1.6.1 | libcst 0.4.2, numpy 1.26.4, scikit-learn 1.6.1 | libcst 1.9.0, numpy 2.5.5, scikit-learn 1.7.2 | see `rq6/README.md` |

Each RQ compares runs made in the same environment. Numbers differ slightly between environments (for example, full TypeCare gets 80.3% top-1 in RQ1 and RQ3/RQ4 and 79.4% in RQ5), so do not mix them across RQs without saying so.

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

Each owner documents their exact commands, code changes (`.patch` files), outputs and the script behind each table in their folder: `rq3_rq4/README.md`, `rq5/README.md`, `rq6/README.md`.

- **RQ3** (`rq3_rq4/`, owner Vidhika Tiwari): error counting vs strict rejection, using the authors' own `STATIC_CLASSIFICATION` switch. Counting wins by 4.5 / 6.8 / 8.2 points (top-1/3/5).
- **RQ4** (`rq3_rq4/`): Tiger alone, re-ranking only, augmentation only and full TypeCare. The two parts overlap: +9.4 and +11.0 alone, +12.5 together.
- **RQ5** (`rq5/`, owner Aparajita De): hide 0, 25, 50, 75, 100% of a project's type labels from TypeCare (SHA-256 of `seed:ID` picks which labels; seeds 1, 2, 3; env variables `TYPECARE_HIDE_PERCENT` and `TYPECARE_HIDE_SEED`); 11 runs. With 25% of labels left TypeCare keeps 97% of its gain.
- **RQ6** (`rq6/`, owner Niharika Elangovan): pyright replaced by mypy through a converter to pyright's output format, run in a Google Colab notebook. mypy gives +6.5 points at top-1 against +12.5 with pyright.

## Known issues and lessons

- The authors' repository does not pin package versions; mismatched `tokenizers`, `huggingface_hub` and `scikit-learn` break it (`scikit-learn==1.6.1` is required for the trained models).
- Outputs are Python pickles that only load with matching code and Python version.
- The pyright step cannot resume if interrupted; RQ5 made it skip finished files.
- The result path is fixed in `config.py`; concurrent runs overwrite each other unless the path includes the setting (RQ5 changed this).
- The released ManyTypes4Py contains 289 leftover `<file>_<k>.py` copies from earlier TypeCare runs that later runs read as project context; removing them lowers full TypeCare from 80.3% to 79.4% top-1 (`rq3_rq4/README.md`).
- The pipeline is not perfectly deterministic (small run-to-run changes, see above).
- The paper is internally inconsistent in two places (Tiger+TypeCare top-1 is 75.8% in the introduction and 78.1% in Table 3; the biggest gain is 40.1% vs 41.2%). We compare against Table 3.

## Contributions

See `CONTRIBUTIONS.md` (also included as an appendix of the report).
