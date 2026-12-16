"""Deterministically merge sharded runs <name>_shard<i>of<n>/ into <name>/.
usage: python merge_shards.py <runs_dir> <name> <n>"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evaluation.per_problem import summarize
runs, name, n = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
shards = [runs / f"{name}_shard{i}of{n}" for i in range(n)]
missing = [str(s) for s in shards if not (s / "summary.json").exists()]
if missing:
    raise SystemExit(f"incomplete shards: {missing}")
out = runs / name
if (out / "summary.json").exists():
    raise SystemExit(f"refusing to overwrite {out}")
out.mkdir(parents=True, exist_ok=True)
recs, metas = [], []
for s in shards:
    recs += [json.loads(l) for l in open(s / "per_problem.jsonl")]
    metas.append(json.load(open(s / "run_meta.json")))
keys = [r["key"] for r in recs]
assert len(keys) == len(set(keys)), "duplicate problems across shards"
with open(out / "per_problem.jsonl", "w") as f:
    for r in recs:
        f.write(json.dumps(r) + "\n")
summ = summarize(recs)
shard_summ = [json.load(open(s / "summary.json")) for s in shards]
for block in ("rejection", "augmentation"):
    summ[block] = {k: sum(x[block][k] for x in shard_summ) for k in shard_summ[0][block]}
summ["cross_check_with_official_eval"] = all(x["cross_check_with_official_eval"] for x in shard_summ)
summ["merged_from"] = [str(s.name) for s in shards]
json.dump(summ, open(out / "summary.json", "w"), indent=2)
json.dump({"merged_from": [str(s) for s in shards], "shard_meta": metas,
           "runtime_sec_total": sum(m.get("runtime_sec", 0) for m in metas)}, open(out / "run_meta.json", "w"), indent=2)
print(name, summ["n_problems"], summ["after_exact"], summ["after_base"])
