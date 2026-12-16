"""Merge the shard results into output/tiger_result.pkl (the file `analysis.run --evaluate` reads)."""
import os, sys, glob, pickle
root = os.path.expanduser("~/TypeCare")
os.chdir(root); sys.path.insert(0, root)
from analysis.run import TigerAnalysis   # noqa: needed so pickle can find the class
files = sorted(glob.glob("output/tiger_shard*.pkl"))
expected = int(sys.argv[1]) if len(sys.argv) > 1 else 16
if len(files) != expected:
    sys.exit(f"ERROR: found {len(files)} shard files, expected {expected}: {files}")
merged, allp = None, []
for f in files:
    with open(f, "rb") as fh:
        a = pickle.load(fh)
    merged = merged or a
    allp.extend(a.problem_list.get_problem_list())
if len(allp) != 2687:
    sys.exit(f"ERROR: merged {len(allp)} problems, expected 2687")
merged.problem_list.problem_list = allp
with open("output/tiger_result.pkl", "wb") as fh:
    pickle.dump(merged, fh)
print(f"merged {len(files)} shards, {len(allp)} problems -> output/tiger_result.pkl")
