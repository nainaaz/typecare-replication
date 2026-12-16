"""Paired comparison: our Tiger+TypeCare rerun vs the authors' saved result.

Run from inside the authors' TypeCare checkout (it imports analysis.run to unpickle):
    python rq1_rq2/analysis/compare_rq1.py output_authors/tiger_result.pkl output/tiger_result.pkl
"""
import sys, os, pickle, random
from math import comb
from collections import Counter
sys.path.insert(0, os.getcwd())
import analysis.run as r
import __main__
for n in dir(r):
    if not n.startswith("__") and not hasattr(__main__, n):
        setattr(__main__, n, getattr(r, n))

def param_of(p):
    name = str(p.proj_result_path).rstrip("/").split("/")[-1]
    if "--" in name and "@" in name:
        parts = name.split("--")
        return "__RET__" if parts[-1] == "return" else parts[-2]
    return name

def norm_file(p):
    f = str(p.file_path)
    pre = f"repos/{p.repo_name}/"
    return f[len(pre):] if f.startswith(pre) else f

def build(path):
    ps = pickle.load(open(path, "rb")).problem_list.problem_list
    d, seen = {}, Counter()
    for p in ps:
        k = (p.repo_name, norm_file(p), p.target, param_of(p))
        seen[k] += 1
        d[k + (seen[k],)] = p
    return d

def hit(p, k, after=True):
    s = p.after_solutions if after else p.before_solutions
    return any(x in p.correct_num_list for x in s[:k])

def mcn(b, c):
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)

A, O = build(sys.argv[1]), build(sys.argv[2])
keys = sorted(set(A) & set(O))
print(f"authors {len(A)} | ours {len(O)} | matched {len(keys)}")
if len(keys) < 0.95 * len(O):
    print("unmatched examples (authors):", list(set(A) - set(O))[:3])
    print("unmatched examples (ours):", list(set(O) - set(A))[:3])
    sys.exit(1)
rng = random.Random(0); n = len(keys)
for k in (1, 3, 5):
    a = [hit(A[x], k) for x in keys]; o = [hit(O[x], k) for x in keys]
    ba = [hit(A[x], k, False) for x in keys]; bo = [hit(O[x], k, False) for x in keys]
    d = [int(y) - int(x) for x, y in zip(a, o)]
    bs = sorted(sum(d[rng.randrange(n)] for _ in range(n)) / n * 100 for _ in range(1000))
    oa = sum(1 for x, y in zip(a, o) if x and not y); oo = sum(1 for x, y in zip(a, o) if y and not x)
    up = sum(1 for b, x in zip(bo, o) if x and not b); dn = sum(1 for b, x in zip(bo, o) if b and not x)
    print(f"\n== Exact top-{k} ==  Tiger alone identical in both runs: {ba == bo}")
    print(f"authors {sum(a)/n*100:.1f}% | ours {sum(o)/n*100:.1f}% | diff {sum(d)/n*100:+.2f} pts (95% CI {bs[25]:+.2f} to {bs[975]:+.2f})")
    print(f"only authors right {oa} | only ours right {oo} | McNemar p = {mcn(oa, oo):.3g}")
    print(f"our run, TypeCare vs Tiger alone: fixed {up}, broke {dn}, McNemar p = {mcn(up, dn):.3g}")
c = Counter(((O[x].cat), bool(O[x].generic)) for x in keys if hit(O[x], 1) and not hit(A[x], 1))
print("\nonly-we-get-right at top-1, by (category, generic):", dict(c))
