"""Per-problem comparison of two runs (keys normalised: authors' pickle prefixes file paths with repos/<repo>/).
usage: python compare_runs.py <reference per_problem.jsonl> <run per_problem.jsonl> [n_examples]"""
import gzip, json, sys
open_ = lambda f: gzip.open(f, "rt") if f.endswith(".gz") else open(f)
def norm(r):
    f = r["file"]; p = f"repos/{r['repo']}/"
    if f.startswith(p): f = f[len(p):]
    return f"{r['repo']}::{f}::{r['target']}::{','.join(r['params'])}"
A = {norm(json.loads(l)): json.loads(l) for l in open_(sys.argv[1])}
R = [json.loads(l) for l in open_(sys.argv[2])]
n_ex = int(sys.argv[3]) if len(sys.argv) > 3 else 8
miss = [r for r in R if norm(r) not in A]
R = [r for r in R if norm(r) in A]
same = [r for r in R if A[norm(r)]["after"] == r["after"]]
t1 = lambda rows, src: sum(1 for r in rows if (A[norm(r)] if src == "ref" else r)["after_exact_rank"] == 0)
print(f"matched {len(R)} (unmatched {len(miss)}); identical final ranking: {len(same)}/{len(R)}")
print(f"top1 exact  ref={t1(R,'ref')}  run={t1(R,'run')}")
print(f"top1 flips: ref-only-correct={sum(1 for r in R if A[norm(r)]['after_exact_rank']==0 and r['after_exact_rank']!=0)} run-only-correct={sum(1 for r in R if A[norm(r)]['after_exact_rank']!=0 and r['after_exact_rank']==0)}")
for r in [r for r in R if A[norm(r)]["after"] != r["after"]][:n_ex]:
    a = A[norm(r)]
    print("-", norm(r), "| expects", r["expects"], "| ref top3", a["after_top5_preds"][:3], "| run top3", r["after_top5_preds"][:3], "| aug", (r["stats"] or {}).get("aug_source"))
