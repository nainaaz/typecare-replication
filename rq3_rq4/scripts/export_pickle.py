"""Export an existing TypeCare result pickle (e.g. the authors' output/tiger_result.pkl)
to per_problem.jsonl + summary.json, cross-checked against the official evaluation code.

usage: python typecare-experiments/scripts/export_pickle.py <result.pkl> <out_dir> [label]
"""
import os, pickle, sys, json
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
os.chdir(REPO)
import analysis.run  # noqa: F401  (classes needed for unpickling)
from analysis.run import TigerAnalysis, TypeGenAnalysis, TypeT5Analysis, ExampleAnalysis  # noqa: F401
from evaluation.per_problem import export_run

pkl, out = sys.argv[1], sys.argv[2]
label = sys.argv[3] if len(sys.argv) > 3 else Path(pkl).stem
with open(pkl, "rb") as f:
    obj = pickle.load(f)
s = export_run(obj, out, {"source_pickle": str(Path(pkl).resolve()), "label": label})
print(json.dumps({k: s[k] for k in ("n_problems", "before_exact", "after_exact", "before_base", "after_base", "cross_check_with_official_eval")}, indent=1))
