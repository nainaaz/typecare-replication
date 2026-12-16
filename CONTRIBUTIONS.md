# Contributions statement

We shared most of the work. All four members contributed to the mid-point report, built the final presentation and slides together, and wrote and edited the final report. Each member also added their own folder, scripts and results to this repository, which Naina created. Below are the parts each member was primarily responsible for.

**Naina Singh**
- Got the authors' code running on the COOK cluster (Python 3.11 environment, pyright/node fix, data download, `Pool()` patch).
- Wrote the sharded RQ1 pipeline (`rq1_rq2/cluster/`), ran the full Tiger rerun on 2,687 problems and the repeat-run check; wrote `rq1_rq2/analysis/compare_rq1.py` (paired McNemar tests, bootstrap intervals); analysed RQ1 and RQ2.
- Created the replication repository and its top-level README, and merged the team's sections into the final report and the slides.

**Vidhika Tiwari**
- RQ3 (error counting vs strict rejection) and RQ4 (re-ranking vs augmentation): set up a separate pinned COOK environment (Python 3.11.13, libcst 0.4.2 built with Rust, pyright 1.1.390); added configuration modes to the authors' re-ranker using its own switches, a per-problem exporter cross-checked against the authors' evaluation, and 15 unit tests (`rq3_rq4/rq3_rq4.patch`, `rq3_rq4/tests/`).
- Ran 12 configurations on all 2,687 problems as 32 Slurm jobs (sharded where fresh pyright runs exceeded the 2-hour limit), on both the released dataset and a cleaned copy, with private hard-linked dataset copies so parallel runs never modified shared data.
- Wrote the RQ3/RQ4 analysis (`rq3_rq4/scripts/analyze.py`: exact/base tables, McNemar tests, problem- and project-level bootstrap CIs, interaction analysis, rejection statistics, disagreement examples).
- Found the 289 stray candidate files left in the released dataset and tested the causes of the gap to the paper: ruled out the pyright version and the unused augmentation filter, and traced the gap to augmentation and re-ranking differences between the released code and the authors' saved outputs.

**Aparajita De**
- RQ5 (hiding type labels): designed the experiment; wrote the hash-based label hiding (`analysis/label_masking.py` and the changes to `count_annotations` and `ProjectUsageInfos`, in `rq5/rq5.patch`).
- Ran the pyright pre-analysis on COOK as 4 parallel, resumable jobs, then the 11 RQ5 runs (5 hiding levels, 3 seeds for 25/50/75%).
- Wrote the RQ5 analysis scripts (`rq5/scripts/`: results tables, McNemar tests, added-guess counts, Figure 1, per-problem export); found that the label-based "add new guesses" step explains most of the drop.

**Niharika Elangovan**
- RQ6 (mypy): designed the experiment and wrote the converter that lets TypeCare use mypy's error output in place of pyright's.
- Ran the RQ6 experiments in Google Colab because COOK was unavailable at the time (notebook at rq6/project code.ipynb).
- Wrote the RQ6 analysis in the same notebook, comparing the mypy results against the pyright baseline.
