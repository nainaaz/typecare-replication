# RQ5: Does TypeCare help less when a project has fewer type labels? (owner: Aparajita De)

TypeCare reads the type annotations ("labels") a project already has, both to reorder Tiger's guesses and
to add new guesses. RQ5 hides 0, 25, 50, 75 or 100% of each project's existing labels from TypeCare and
measures how much TypeCare still improves on Tiger alone. Labels are hidden only from what TypeCare reads,
not from the code on disk, so the slow pyright pre-analysis is run once and reused by all 11 runs.

**Main result:** with 25% of labels left, TypeCare keeps 97% of its top-1 improvement (no significant
change); with no labels it loses about 40% of it (+11.6 -> +7.2 points top-1, p = 3.6e-20). With 75% of
labels left it is slightly *better* than with all of them (+1.5 points, all 3 seeds, p < 1e-7).

## What is in this folder

| Path | What it is |
|---|---|
| `rq5.patch` | All our changes to the authors' code (applies cleanly to `v1.0.2`) |
| `slurm/tiger-pre.sbatch` | pyright pre-analysis, split into 4 parallel jobs |
| `slurm/rq5-one.sbatch` | one RQ5 run: `sbatch rq5-one.sbatch <hide%> <seed>` |
| `slurm/rq5.sbatch` | all 11 RQ5 runs in one job, skipping runs that already finished |
| `scripts/rq5_results.py` | reads the 11 `.pkl` results, writes `rq5_runs.csv`, `rq5_summary.csv` (Table 7) and `rq5_gain.png/pdf` (slide figure) |
| `scripts/rq5_paired.py` | reads the `.pkl` results, prints the 10 McNemar tests and added-guess counts (Table 8) |
| `scripts/make_report_figure.py` | Figure 1 of the report, from `rq5_summary.csv` |
| `scripts/export_per_problem.py` | writes `rq5_per_problem.csv` (one row per problem) from the `.pkl` results |
| `scripts/rq5_from_csv.py` | recomputes Table 7 and Table 8 from `rq5_per_problem.csv` alone (no pickles, standard library only) |
| `scripts/run_local.py` | wrapper to run the pickle scripts on Python 3.11 (the pickles were written by 3.13) |
| `requirements_cook.txt` | exact versions of the packages we installed on COOK (`pip list --format=freeze`) |
| `results/` | small result files: CSVs, Table 8 text, figures, and the closing summary of each run's log |

## Environment

| | |
|---|---|
| Machine | UMass COOK cluster, Slurm, `gtx` partition. Each RQ5 run: 1 GPU, 8 CPUs, 32 GB, about 2 h. Pre-analysis: 4 array jobs, 11 CPUs each, about 2 h |
| Python | 3.13, from the cluster module `llm-r580/2026.09` (path in our logs: `/nfs/opt/modules/software/llm-r580/2026.09/lib/python3.13/`). Exact version: 3.13.15 |
| pyright | 1.1.414 |
| numpy | 2.5.5 |
| scikit-learn | 1.7.2. TypeCare's saved models were made with 1.6.1, so they load with an `InconsistentVersionWarning` (seen in every run log) |
| libcst | 1.9.0 (newer than the 0.4.2 in the top-level setup; this is what builds on Python 3.13) |
| Other packages | the COOK module provides Python, PyTorch and scikit-learn; the other 73 packages, with exact versions, are in `requirements_cook.txt`, installed into a personal folder (`typecare-packages`) that the `.sbatch` files put on `PYTHONPATH` and `PATH` |
| Authors' code | `kupl/TypeCare` commit `22199f8` (= `v1.0.2` plus two README-only commits; `rq5.patch` applies cleanly to `v1.0.2`) |

This is **not** the same environment as the RQ1/RQ2 rerun in `rq1_rq2/`: pyright is the same (1.1.414), but
Python (3.13.15 vs. 3.11.13), numpy (2.5.5 vs. 1.26.4) and scikit-learn (1.7.2 vs. 1.6.1) differ.
Our full-label run (0% hidden) gives top-1 79.4%, while the RQ1 rerun gives 80.3%. RQ5 only compares runs
made in the RQ5 environment with each other, so this does not affect RQ5's conclusions.

## Install (the RQ5 environment)

The RQ5 numbers come from this environment, not the Python 3.11 one in the top-level README. The RQ5 code
also runs there, but expect top-1 numbers about 1 point different (see above).

```bash
# on COOK
module load llm-r580/2026.09            # Python 3.13.15, PyTorch, scikit-learn 1.7.2
pip install --target ~/typecare-packages -r ~/typecare-replication/rq5/requirements_cook.txt
export PYTHONPATH="$HOME/TypeCare/TypeT5/src:$HOME/typecare-packages:$PYTHONPATH"
export PATH="$HOME/typecare-packages/bin:$PATH"
python --version; pyright --version     # expect 3.13.15 and 1.1.414
```

If you use another folder than `~/typecare-packages`, change the two paths in the `.sbatch` files to match.

## What `rq5.patch` changes

| File | Change |
|---|---|
| `analysis/label_masking.py` (new) | `collect_annotation_keys` lists every parameter/return annotation in a file as a key `file\|Class.func\|param\|name` or `file\|Class.func\|return`. `select_hidden_annotations` sorts a project's keys by `SHA-256("<seed>:<key>")` and hides the first `hide% x total` of them |
| `analysis/naive_static_analysis.py` | `ProjectUsageInfos.update_usage_infos` collects all keys of a project, picks the hidden set, and blanks those annotations (this is what TypeCare uses to add new guesses) |
| `analysis/run.py` | `count_annotations` skips hidden annotations (this is what TypeCare uses to reorder guesses); each analysis builds the project's hidden set before counting |
| `config.py` | the result file name includes the setting, `output/tiger_result_hide{P}_seed{S}.pkl`; the project root is this checkout instead of `~/TypeCare` |
| `pre_analysis/run.py` | not RQ5-specific, needed to finish the pyright step: `SHARD_COUNT`/`SHARD_INDEX` split projects across jobs, problems that already have `removed.json` are skipped (resume), and `Pool()` uses only the CPUs Slurm gave the job |

**The two environment variables** (read in `label_masking.py` and `config.py`):

- `TYPECARE_HIDE_PERCENT` (0-100, default 0): share of each project's annotations to hide.
- `TYPECARE_HIDE_SEED` (default 0): which random pick. The ranking is a fixed hash, so the same seed always
  hides the same labels, and for one seed a higher percentage hides everything a lower one did, plus more.

With both unset (or 0) nothing is hidden and TypeCare behaves like the authors' code.

## Reproduce

Assumes the authors' code and data are set up as in the top-level README ("Get the code and data",
"Install") in `~/TypeCare`, and this repo is cloned to `~/typecare-replication`. In the `.sbatch` files,
replace `/nfs/cook-home/aparajitade/typecare-packages` with your own package folder and make sure
`TypeT5/src` is on `PYTHONPATH`.

```bash
cd ~/TypeCare
git apply ~/typecare-replication/rq5/rq5.patch
mkdir -p logs output

# 1. pyright pre-analysis, once (4 parallel jobs, about 2 h)
sbatch ~/typecare-replication/rq5/slurm/tiger-pre.sbatch

# 2. The 11 RQ5 runs, after step 1 has finished. One job per setting; --dependency=singleton in the
#    script makes them run one after another (about 2 h each).
sbatch ~/typecare-replication/rq5/slurm/rq5-one.sbatch 0 0
for s in 1 2 3; do for p in 25 50 75; do sbatch ~/typecare-replication/rq5/slurm/rq5-one.sbatch $p $s; done; done
sbatch ~/typecare-replication/rq5/slurm/rq5-one.sbatch 100 0
```

Each job runs exactly:

```bash
TYPECARE_HIDE_PERCENT=<hide%> TYPECARE_HIDE_SEED=<seed> python -m analysis.run --tool=tiger
```

The 11 settings are 0% hidden (seed 0), 25/50/75% hidden (seeds 1, 2, 3) and 100% hidden (seed 0). The seed
makes no difference at 0% and 100%, so those are run once. `slurm/rq5.sbatch` runs the same 11 settings in a
single job, but needs more than its 6 h limit; resubmit it until all are done (it skips finished runs).

**Where results go:** each run writes `output/tiger_result_hide{P}_seed{S}.pkl` (for example
`output/tiger_result_hide25_seed1.pkl`) and its log to `logs/rq5_hide{P}_seed{S}.txt`. The end of each log
prints TypeCare's top-k tables; those summaries are in `results/log_summaries/`.

```bash
# 3. Tables and figures, from ~/TypeCare (the scripts need TypeCare's classes to load the .pkl files)
cp ~/typecare-replication/rq5/scripts/*.py .
python rq5_results.py                                  # rq5_out/rq5_runs.csv, rq5_summary.csv, rq5_gain.png/pdf
python rq5_paired.py                                   # Table 8: McNemar tests and added guesses (printed)
python make_report_figure.py rq5_out/rq5_summary.csv   # Figure 1: rq5_gain_report.pdf/png
python export_per_problem.py rq5_per_problem.csv       # per-problem CSV
```

On a Python 3.11 machine, run the pickle scripts through the wrapper, e.g. `python run_local.py rq5_paired.py`.

### Check the numbers without rerunning anything

`results/rq5_per_problem.csv` has, for each of the 2,687 problems, the rank of the first correct guess for
Tiger alone and after TypeCare in each of the 11 runs. From a clean clone, with Python 3 (and matplotlib
for the figure):

```bash
cd ~/typecare-replication/rq5/results
python3 ../scripts/rq5_from_csv.py rq5_per_problem.csv /tmp/rq5_check   # Table 7 CSVs and Table 8
python3 ../scripts/make_report_figure.py /tmp/rq5_check/rq5_summary.csv  # Figure 1
```

We checked that this gives files identical to `results/rq5_runs.csv` and `results/rq5_summary.csv`, the
same Table 8 as `rq5_paired.py`, and the same Figure 1.

## How each report table and figure is made

| In the final report (Section 4.2) | Made by | File in `results/` |
|---|---|---|
| Figure 1: gain over Tiger vs. labels left, top-1/3/5, by type group, mean and SD over seeds | `make_report_figure.py` on `rq5_summary.csv` | `rq5_gain_report.pdf/png` |
| Table 7: gain in points by labels left and type group | `rq5_results.py` or `rq5_from_csv.py` (columns `gain_mean`, `gain_sd`) | `rq5_summary.csv` (per run: `rq5_runs.csv`) |
| Table 8: top-1 changes vs. the full-label run, McNemar p, added guesses | `rq5_paired.py` or `rq5_from_csv.py` | `rq5_table2.txt`, `rq5_paired_output.txt` |
| RQ5 results slide figure | `rq5_results.py` | `rq5_gain.png/pdf` |

**Statistics.** Top-k accuracy follows TypeCare's own evaluation, exact match: a problem is correct at k if
one of its first k answers is in `correct_num_list`, and every problem counts in the denominator. Gain =
after% - before%, in percentage points. McNemar: exact two-sided binomial test on the problems whose top-1
correctness differs between a run and the full-label run; 10 tests, Bonferroni cutoff 0.05/10 = 0.005.

## Limitations

- pyright still sees every label (labels are hidden only from what TypeCare reads), so the pyright error
  counts are those of the fully labelled project.
- Labels are hidden at random, not taken from projects that really have few labels.
- 3 seeds per partial level.
