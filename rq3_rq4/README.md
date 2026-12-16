# RQ3 and RQ4 (owner: Vidhika Tiwari)

- **RQ3 (paper Table 8):** is counting new type-checker errors better than discarding every guess that causes one?
- **RQ4 (paper Table 7):** how much do re-ranking and augmentation (adding new guesses) help alone and together?

Every number below is from runs on all 2,687 Tiger problems (ManyTypes4Py test set), with the authors' code at release `v1.0.2` plus `rq3_rq4.patch`.

## Results

Exact match, top-1 / top-3 / top-5 (%). "Paper" is Table 7 or Table 8 of the paper.

| Configuration (`results/runs/<name>`) | Ours | Paper |
|---|---|---|
| Tiger alone (`baseline`) | 67.8 / 78.0 / 80.2 | 67.8 / 78.0 / 80.2 |
| Re-ranking only (`rerank_only`) | 77.2 / 81.7 / 82.3 | 76.7 / 81.6 / 82.2 (T7) |
| Augmentation only (`augment_only_cached`) | 78.8 / 87.5 / 88.8 | 75.5 / 83.5 / 84.8 (T7) |
| Full TypeCare, error counting (`full_cached`) | 80.3 / 85.9 / 87.5 | 78.1 / 83.7 / 85.0 (T7) |
| Strict rejection inside TypeCare (`strict_filter_cached`) | 75.8 / 79.1 / 79.3 | n/a |
| Strict rejection on Tiger's list (`strict_filter_baseline`) | 72.0 / 76.7 / 77.1 | 71.7 / 75.0 / 75.3 (T8 "w/ filter") |
| Strict rejection + fall back to the full list if all rejected (`strict_filter_fallback_cached`) | 80.3 / 84.1 / 84.8 | n/a (sensitivity check) |

Base match, paired tests and confidence intervals: `results/rq4_tables.md`, `results/rq3_tables.md`, `results/analysis.json`.

**RQ4.**
- Re-ranking only matches the paper within 1 point at every k.
- The two parts are strongly **sub-additive** (exact top-1):

  | Over Tiger alone | Gain (points) |
  |---|---|
  | Re-ranking only | +9.4 |
  | Augmentation only | +11.0 |
  | Sum of the two | +20.4 |
  | Full TypeCare (both) | +12.5 |
  | Per-problem interaction | −7.9 (95% CI −9.3 to −6.5) |

- Augmentation alone beats full TypeCare at top-3 and top-5 (McNemar p < 0.001).
- On parametrized types at top-1, augmentation alone also beats full TypeCare: 53.8% vs 42.0%.

**RQ3.**
- Error counting beats strict rejection at every k: −4.5 / −6.8 / −8.2 points for strict rejection, all McNemar p < 0.001.
- 79% of candidate types (21,566 of 27,451) cause at least one new pyright alarm.
- In 289 problems every candidate is rejected. In 287 problems the correct type is in TypeCare's list but strict rejection removes it.
- Where the two methods put a different answer first (136 problems), counting is right 128 times and rejection 8. Examples are in `results/disagreement_examples.jsonl`.
- The paper's Table 8 most likely filters Tiger's own list: our top-1 matches it within 1 point, and our top-3/5 are about 1.7 points higher.

**Statistics.** McNemar exact test on paired problems, and percentile bootstrap 95% CIs (10,000 resamples, seed 520) by problem and by project (841 clusters).

## Why full TypeCare is 80.3, not 78.1

We tested each candidate explanation directly (top-1 exact):

| Hypothesis | Run(s) | Top-1 | Verdict |
|---|---|---|---|
| Pyright version is not pinned | `full_pyright390` vs `full_pyright_latest` (1.1.390 vs 1.1.414) | 80.2 vs 80.2 | ruled out |
| 289 stray `<file>_<k>.py` copies in the released ManyTypes4Py (annotation-only, leftovers of earlier TypeCare runs, read as project context) | `*_clean` runs, copies removed | 80.3 → 79.4 | explains 0.9 |
| `check_var_change` computes `new_suggested_types` but never uses it | `full_augdedup_cached` (`TYPECARE_AUG_DEDUP=1`) | 80.4 | ruled out |
| The authors' saved outputs came from different code than the release | per-problem diff (`scripts/compare_runs.py`) | +77 / −17 problems | most likely |

- In 729 of 2,687 problems our augmentation suggests different types from the authors' saved `candidate_types.json`; in 558 of these the authors suggested none.
- The authors' saved pickle also uses a different file-path format (`repos/<repo>/…`) from the released data.
- This also means the top-level README's "pyright not pinned" explanation for RQ1 does not hold.
- RQ3 and RQ4 compare our own runs with each other, so their conclusions do not depend on this gap.

## Environment

| | |
|---|---|
| Machine | UMass COOK, Slurm `gtx` partition, 1 job = 4 CPUs, 16 GB, ≤ 2 h (GPU requested only because the partition requires it; nothing uses it) |
| Python | 3.11.13 |
| pyright | 1.1.390 (the version recorded in the authors' saved outputs), plus 1.1.414 for `full_pyright_latest*` |
| Key packages | libcst 0.4.2 (built from source with Rust 1.100), scikit-learn 1.6.1, numpy 1.26.4, torch 2.8.0+cpu, transformers 4.55.2 |
| Full list | `environment/cook_versions.txt`, `environment/cook_pip_freeze.txt`; every run also writes `run_meta.json` (git commit, pyright version, packages, Slurm variables) |

Runtime: 17 to 87 min per job. All 31 jobs plus the diagnostic run took about 3 hours on 7 nodes.

## What `rq3_rq4.patch` changes (apply to `v1.0.2`)

- **`run/rerank.py`:**
  - `configure(mode=…)` sets the authors' existing switches:

    | Mode | Switches |
    |---|---|
    | `full` | default |
    | `rerank_only` | `CONTEXT_CANDIDATE=False` |
    | `augment_only` | `STATIC_ANALYSIS=False`, `CONTEXT_SCORE=False`; augmented candidates first, Tiger's order kept |
    | `baseline` | everything off |
    | `strict_filter` | full + `STATIC_CLASSIFICATION=True` |
    | `strict_filter_baseline` | baseline + `STATIC_CLASSIFICATION=True` |

  - Optional fall back to the unfiltered list when strict rejection removes everything (`--strict-fallback original`).
  - Augmentation output goes to a per-run directory instead of the shared `data/`.
  - The authors' saved pyright output is reused only when our suggested types are identical (`--reuse-cached-candidates`).
  - Per-problem rejection and augmentation counts.
  - Opt-in `TYPECARE_AUG_DEDUP=1` diagnostic.
- **`run/run_static_analysis.py`:** deletes the temporary `<file>_<k>.py` copies after pyright. The original code leaves them in the dataset, where later runs read them.
- **`analysis/run.py`:** CLI flags `--mode`, `--strict-fallback`, `--output-dir`, `--candidate-dir`, `--reuse-cached-candidates`, `--offset`/`--limit`. Exports per-problem results. Refuses to overwrite the authors' `output/*.pkl`.
- **`evaluation/per_problem.py` (new):** per-problem ranks. Asserts equality with the authors' `evaluation/eval.py` counts on every run.
- **`config.py`:** `TYPECARE_HOME`. **`pre_analysis/run.py`:** `Pool()` capped at the Slurm CPUs.

`tests/test_modes.py` holds 15 unit tests on the real `rerank()`:
- error-counting order, strict rejection with and without fallback
- each mode's ordering
- no writes into `data/`

## Reproduce

Get the code and data as in the top-level README (TypeCare `v1.0.2`, TypeT5, `pre_computed.tar.zst`, `ManyTypes4Py.tar.zst`). Then, on COOK:

```bash
cd ~/TypeCare && git checkout v1.0.2
mkdir typecare-experiments                                           # the scripts expect this location
cp -r /path/to/typecare-replication/rq3_rq4/{rq3_rq4.patch,scripts,slurm,setup,tests,environment} typecare-experiments/
# (not results/: run_config.sbatch refuses to overwrite a run whose summary.json exists)
git apply typecare-experiments/rq3_rq4.patch
mkdir -p logs

# one-time: venv ~/typecare-env (Python 3.11, libcst 0.4.2 via user-local Rust, pyright 1.1.390,
# nodejs-wheel-binaries), downloads the data, checks `python -m analysis.run --evaluate` (~1.5 h)
sbatch typecare-experiments/setup/setup_cook.sbatch
python -m pytest typecare-experiments/tests                          # 15 tests

# configurations are rows of slurm/configs.tsv (0-11); TREE=released (default) or TREE=clean
sbatch --array=0,3,4,6,7,9,10 typecare-experiments/slurm/run_config.sbatch                      # single jobs
for s in 0 1 2; do SHARDS=3 SHARD=$s sbatch --array=1,2,5,8 typecare-experiments/slurm/run_config.sbatch; done
TREE=clean sbatch --array=0,3,4,6,7,9 typecare-experiments/slurm/run_config.sbatch
for s in 0 1 2; do TREE=clean SHARDS=3 SHARD=$s sbatch --array=1,2 typecare-experiments/slurm/run_config.sbatch; done
sbatch --array=11 typecare-experiments/slurm/run_config.sbatch                                   # dedup diagnostic

# merge the 3-way shards (fresh-pyright configs need ~8 s per problem, over the 2 h limit)
for n in full_pyright390 full_pyright_latest augment_only_pyright390 strict_filter_pyright390 \
         full_pyright390_clean full_pyright_latest_clean; do
  python typecare-experiments/scripts/merge_shards.py typecare-experiments/results/runs $n 3; done

# tables, tests, CIs, interaction, figures (results/rq3/, results/rq4/, figures/)
python typecare-experiments/scripts/analyze.py --primary cached
python typecare-experiments/scripts/analyze.py --primary pyright390 --out typecare-experiments/variants/pyright390
python typecare-experiments/scripts/compare_runs.py <authors per_problem.jsonl> typecare-experiments/results/runs/full_cached/per_problem.jsonl
```

Each run writes to `results/runs/<config name>[_clean]/`:
- `per_problem.jsonl` (gzipped in this repo; the scripts read `.gz` directly)
- `summary.json` (top-k counts, rejection and augmentation totals)
- `run_meta.json`

The authors' saved result, exported the same way, is in `results/runs/authors_precomputed/` (`scripts/export_pickle.py`).

**Reproduce the tables without the cluster**, from this repo's files only:

```bash
python scripts/analyze.py --runs results/runs --primary cached --out /tmp/rq34
```

The output is identical to `results/rq3_tables.md` and `results/rq4_tables.md`.

## Files

| Path | What |
|---|---|
| `rq3_rq4.patch` | all changes to the authors' code |
| `slurm/run_config.sbatch`, `slurm/configs.tsv` | one job per configuration; private hard-linked dataset copy per job (`scripts/make_worktree.py`) so concurrent runs never touch the shared data |
| `setup/setup_cook.sbatch` | environment and data setup |
| `scripts/analyze.py` | RQ3/RQ4 tables (exact and base), McNemar, bootstrap CIs, interaction, gain sources, rejection stats, figures |
| `scripts/compare_runs.py` | per-problem comparison with the authors' saved result |
| `scripts/merge_shards.py`, `scripts/export_pickle.py` | merge shards; export any result pickle to per-problem JSON |
| `scripts/find_stray_copies.py` | finds the stray annotation-only copies (`environment/stray_candidate_copies.tsv`) |
| `scripts/make_slide_charts.py` | the two slide charts (`slides/rq3_chart.png`, `slides/rq4_chart.png`) |
| `results/` | tables, `analysis.json`, figures, disagreement examples, every run's summary and per-problem file, variants for pyright 1.1.390 and the clean dataset |

## Caveats

- **Fresh pyright runs.** They resolve third-party imports against our venv, not the authors' Docker image. `*_cached` runs reuse the authors' pyright output where possible; `*_pyright390` runs redo everything. The two agree within 0.1 point.
- **Our reading of the paper.**
  - The paper gives no code for "augmentation only" or for its Table 8 filter, so those runs are our reading of the text.
  - The paper does not say what happens when every guess is rejected. We return an empty list and report the fall-back variant separately.
- **Base-match "before" metric.** `evaluation/eval.py` computes it from `problem.preds`, not `before_solutions`. We keep the authors' definition.
