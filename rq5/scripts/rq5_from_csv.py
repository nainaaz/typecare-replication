"""Recompute every RQ5 number in the report from results/rq5_per_problem.csv alone
(no TypeCare code, no .pkl files, standard library only).

    python rq5_from_csv.py ../results/rq5_per_problem.csv [out_dir]

Writes to out_dir (default: current folder):
  rq5_runs.csv        top-k before/after/gain per run and type group  (same as rq5_results.py)
  rq5_summary.csv     mean and SD over seeds per hiding level         (Table 1; input of make_report_figure.py)
  rq5_table2.txt      exact McNemar tests vs. the full-label run, and added-guess counts (Table 2)
"""
import csv, math, statistics, sys
from collections import defaultdict
from pathlib import Path

src = Path(sys.argv[1] if len(sys.argv) > 1 else "rq5_per_problem.csv")
out = Path(sys.argv[2] if len(sys.argv) > 2 else ".")
out.mkdir(parents=True, exist_ok=True)
rows = list(csv.DictReader(open(src)))
runs = sorted({tuple(map(int, c[len("after_rank_h"):].split("_s"))) for c in rows[0] if c.startswith("after_rank_h")})
GROUPS, KS = ["All", "Elementary", "Parametrized", "User-defined"], [1, 3, 5]

def hit(rank, k):
    return rank != "" and int(rank) <= k

def pct(sel, col, k):
    return 100.0 * sum(hit(r[col], k) for r in sel) / len(sel)

# ---- Table 1 inputs: same rounding as rq5_results.py
per_run = []
for h, s in runs:
    for g in GROUPS:
        sel = rows if g == "All" else [r for r in rows if r["group"] == g]
        for k in KS:
            b, a = pct(sel, "before_rank", k), pct(sel, f"after_rank_h{h}_s{s}", k)
            per_run.append(dict(hide_pct=h, labels_left_pct=100 - h, seed=s, group=g, n=len(sel), k=k,
                                before_pct=round(b, 2), after_pct=round(a, 2), gain_pts=round(a - b, 2)))
summary = []
for h in sorted({h for h, _ in runs}):
    for g in GROUPS:
        for k in KS:
            sel = [r for r in per_run if r["hide_pct"] == h and r["group"] == g and r["k"] == k]
            gains = [r["gain_pts"] for r in sel]
            summary.append(dict(hide_pct=h, labels_left_pct=100 - h, group=g, k=k, n_seeds=len(sel),
                                n_problems=sel[0]["n"], before_pct=sel[0]["before_pct"],
                                after_mean=round(statistics.mean(r["after_pct"] for r in sel), 2),
                                gain_mean=round(statistics.mean(gains), 2),
                                gain_sd=round(statistics.stdev(gains), 2) if len(gains) > 1 else 0.0))
for name, data in [("rq5_runs.csv", per_run), ("rq5_summary.csv", summary)]:
    with open(out / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]))
        w.writeheader(); w.writerows(data)

# ---- Table 2: exact two-sided McNemar test on top-1 correctness vs. the full-label run (hide 0, seed 0)
def mcnemar(b, c):
    n, k = b + c, min(b, c)
    return 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)

lines = ["Top-1, each run vs. the full-label run (0% hidden). lost = right -> wrong, gained = wrong -> right.",
         "Exact two-sided McNemar test. Bonferroni cutoff for 10 tests: 0.05/10 = 0.005.", ""]
lines.append(f"{'run (labels left)':<24}{'lost':>6}{'gained':>8}{'net':>6}{'p':>12}  {'Bonf.':<6}")
base = "after_rank_h0_s0"
for h, s in runs:
    if (h, s) == (0, 0):
        continue
    col = f"after_rank_h{h}_s{s}"
    lost = sum(hit(r[base], 1) and not hit(r[col], 1) for r in rows)
    gained = sum(hit(r[col], 1) and not hit(r[base], 1) for r in rows)
    p = mcnemar(lost, gained)
    lines.append(f"hide{h:>3}% s{s} ({100-h:>3}% left){'':<4}{lost:>6}{gained:>8}{gained - lost:>+6}{p:>12.2g}  {'yes' if p < 0.005 else 'no':<6}")
lines += ["", "Guesses TypeCare added itself (not in Tiger's top 10):",
          f"{'run (labels left)':<24}{'correct top-1 that are added':>30}{'problems with any added guess':>32}"]
for h, s in runs:
    lines.append(f"hide{h:>3}% s{s} ({100-h:>3}% left){'':<4}{sum(r[f'top1_added_h{h}_s{s}'] == '1' for r in rows):>30}"
                 f"{sum(r[f'any_added_h{h}_s{s}'] == '1' for r in rows):>32}")
(out / "rq5_table2.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
print(f"\nwrote {out}/rq5_runs.csv, rq5_summary.csv, rq5_table2.txt")
