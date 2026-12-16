"""Write rq5_per_problem.csv: one row per problem (2,687), with the rank of the first correct
answer before TypeCare (Tiger alone) and after TypeCare in each of the 11 RQ5 runs.
This lets anyone recompute Table 1, Table 2 and Figure 1 without the large .pkl files
(see rq5_from_csv.py).

Run from the TypeCare folder that holds output/tiger_result_hide{P}_seed{S}.pkl,
with TypeCare's code importable (same setup as rq5_results.py):
    python export_per_problem.py [out.csv]
On a Python 3.11 machine:  python run_local.py export_per_problem.py [out.csv]

Columns
  repo_name, file_path, target, params   identify the problem
  group            Elementary / Parametrized / User-defined (same split as the paper's Table 6)
  before_rank      1-based rank of the first correct guess in Tiger's top 10 (blank = none)
  after_rank_hP_sS rank of the first correct guess after TypeCare, run with P% hidden, seed S
  top1_added_hP_sS 1 if TypeCare's top-1 answer is correct AND is a guess TypeCare added (not in Tiger's top 10)
  any_added_hP_sS  1 if TypeCare added at least one guess for this problem
"""
import csv, pathlib, pickle, re, sys
import __main__, analysis.run as R
for n, o in vars(R).items():
    if isinstance(o, type) and not hasattr(__main__, n):
        setattr(__main__, n, o)

def group(p):
    if p.cat == "builtins":
        return "Elementary" if p.generic is False else "Parametrized"
    return "User-defined"

def rank(solutions, correct):
    for i, s in enumerate(solutions):
        if s in correct:
            return i + 1
    return ""

runs = {}
for f in sorted(pathlib.Path("output").glob("tiger_result_hide*_seed*.pkl")):
    h, s = map(int, re.findall(r"hide(\d+)_seed(\d+)", f.name)[0])
    ps = pickle.load(open(f, "rb")).problem_list.get_problem_list()
    runs[(h, s)] = {(p.repo_name, p.file_path, p.target, "|".join(map(str, p.params))): p for p in ps}
keys = list(runs[(0, 0)])
assert all(set(r) == set(keys) for r in runs.values()) and len(keys) == len(set(keys))
order = sorted(runs)
cols = ["repo_name", "file_path", "target", "params", "group", "before_rank"]
for h, s in order:
    cols += [f"after_rank_h{h}_s{s}", f"top1_added_h{h}_s{s}", f"any_added_h{h}_s{s}"]
out = sys.argv[1] if len(sys.argv) > 1 else "rq5_per_problem.csv"
with open(out, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(cols)
    for k in keys:
        p0 = runs[(0, 0)][k]
        row = list(k) + [group(p0), rank(p0.before_solutions, p0.correct_num_list)]
        for hs in order:
            p = runs[hs][k]
            assert rank(p.before_solutions, p.correct_num_list) == row[5]  # Tiger alone is identical in every run
            top1 = bool(p.after_solutions) and p.after_solutions[0] in p.correct_num_list
            row += [rank(p.after_solutions, p.correct_num_list),
                    int(top1 and p.after_solutions[0] >= 10), int(len(p.preds) > 10)]
        w.writerow(row)
print(f"wrote {out}: {len(keys)} problems x {len(order)} runs")
