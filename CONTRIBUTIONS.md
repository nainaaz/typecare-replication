# Contributions statement (draft: all four members must agree before submission)

Fill in the names. Be specific; several members may share a part.

**[Name 1]**
- Got the authors' code running on the COOK cluster (Python 3.11 environment, pyright/node fix, data download, `Pool()` patch).
- Wrote the sharded RQ1 pipeline (`cluster/`) and ran the full Tiger rerun on 2,687 problems; wrote `analysis/compare_rq1.py` (paired McNemar tests, bootstrap CIs) and ran the repeat-run check.
- Analysed RQ1 and RQ2; assembled the presentation; [report sections].

**[Name 2]**
- RQ3 (error counting vs strict rejection) and RQ4 (re-ranking vs augmentation): [code changes, runs, statistics]; [report sections].

**Aparajita De**
- RQ5 (hiding type labels): designed the experiment; wrote the hash-based label hiding (`analysis/label_masking.py` and the changes to `count_annotations` and `ProjectUsageInfos`, in `rq5/rq5.patch`).
- Ran the pyright pre-analysis on COOK as 4 parallel, resumable jobs, then the 11 RQ5 runs (5 hiding levels, 3 seeds for 25/50/75%).
- Wrote the RQ5 analysis scripts (`rq5/scripts/`: results tables, McNemar tests, added-guess counts, Figure 1, per-problem export); found that the label-based "add new guesses" step explains most of the drop.
- Wrote the RQ5 report section, its threats to validity and lessons learned, and the RQ5 slides; [other report sections].

**[Name 4]**
- RQ6 (mypy): [converter, runs, analysis]; [report sections].
