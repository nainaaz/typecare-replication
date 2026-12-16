"""Build RQ3 / RQ4 tables, paired statistics and figures from per-problem results.

usage: python typecare-experiments/scripts/analyze.py [--runs DIR] [--primary cached|pyright390]

Inputs : typecare-experiments/results/runs/<config>/per_problem.jsonl (one per configuration)
Outputs: typecare-experiments/results/{rq3,rq4}/*.md|*.json, figures/*.png
Statistics (paired, same 2,687 problems):
  * exact McNemar test on discordant pairs (binomial, two-sided)
  * 95% percentile bootstrap CI of the accuracy difference, resampling
      (a) problems  and  (b) projects (cluster bootstrap; problems from the same
      repository are not independent). 10,000 replicates, seed 520.
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[1]
PAPER = {  # Tiger rows of the paper (Exact Match). Table 7 and Table 8 report Exact only.
    "table7": {"baseline": (67.8, 78.0, 80.2), "rerank_only": (76.7, 81.6, 82.2),
               "augment_only": (75.5, 83.5, 84.8), "full": (78.1, 83.7, 85.0)},
    "table8": {"base": (67.8, 78.0, 80.2), "with_filter": (71.7, 75.0, 75.3)},
    "table3_base_match": {"baseline": (75.8, 85.5, 88.0), "full": (83.4, 89.7, 91.3)},
}
KS = (1, 3, 5)
SEED, B = 520, 10_000
OUT = ROOT  # overridden by --out


def load(runs, name):
    p = runs / name / "per_problem.jsonl"
    if not p.exists():
        p = p.with_suffix(".jsonl.gz")          # repo ships gzipped per-problem files
        if not p.exists():
            return None
    import gzip
    recs = [json.loads(l) for l in (gzip.open(p, "rt") if p.suffix == ".gz" else open(p))]
    return {r["key"]: r for r in recs}


def hits(recs, keys, field, k):
    return np.array([recs[x][field] is not None and recs[x][field] < k for x in keys], dtype=bool)


def acc(v):
    return round(100 * v.mean(), 1)


def mcnemar(a, b):
    n01 = int((~a & b).sum())   # a wrong, b right
    n10 = int((a & ~b).sum())   # a right, b wrong
    p = binomtest(n10, n10 + n01, 0.5).pvalue if n10 + n01 else 1.0
    return {"a_only": n10, "b_only": n01, "p_value": p}


def boot_ci(a, b, groups, rng):
    d = b.astype(float) - a.astype(float)
    n = len(d)
    idx = rng.integers(0, n, size=(B, n))
    prob = np.percentile(d[idx].mean(axis=1) * 100, [2.5, 97.5])
    # project-level cluster bootstrap
    uniq, inv = np.unique(groups, return_inverse=True)
    sums = np.bincount(inv, weights=d)
    cnts = np.bincount(inv)
    gi = rng.integers(0, len(uniq), size=(B, len(uniq)))
    proj = np.percentile(sums[gi].sum(1) / cnts[gi].sum(1) * 100, [2.5, 97.5])
    return [round(x, 2) for x in prob], [round(x, 2) for x in proj], len(uniq)


def compare(A, B_, keys, field, rng, groups):
    out = {}
    for k in KS:
        a, b = hits(A, keys, field, k), hits(B_, keys, field, k)
        ci_p, ci_c, ng = boot_ci(a, b, groups, rng)
        out[f"top{k}"] = {"a": acc(a), "b": acc(b), "diff_pp": round(acc(b) - acc(a), 1),
                          "mcnemar": mcnemar(a, b), "ci95_problem_bootstrap_pp": ci_p,
                          "ci95_project_cluster_bootstrap_pp": ci_c, "n_projects": ng}
    return out


def fmt_p(p):
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default=str(ROOT / "results" / "runs"))
    ap.add_argument("--primary", default="cached", choices=["cached", "pyright390"],
                    help="which augmentation-diagnostics source to report as primary")
    ap.add_argument("--out", default=str(ROOT), help="output root (results/, figures/ are created inside)")
    args = ap.parse_args()
    global OUT
    OUT = Path(args.out)
    runs = Path(args.runs)
    sfx = "_" + args.primary
    names = {
        "baseline": "baseline", "rerank_only": "rerank_only",
        "augment_only": "augment_only" + sfx, "full": "full" + sfx,
        "strict_filter": "strict_filter" + sfx, "strict_filter_baseline": "strict_filter_baseline",
        "strict_filter_fallback": "strict_filter_fallback_cached",
    }
    R = {k: load(runs, v) for k, v in names.items()}
    missing = [names[k] for k, v in R.items() if v is None]
    present = {k: v for k, v in R.items() if v is not None}
    if not present:
        raise SystemExit(f"no runs found in {runs}")
    keys = sorted(set.intersection(*[set(v) for v in present.values()]))
    any_run = next(iter(present.values()))
    groups = np.array([any_run[x]["repo"] for x in keys])
    rng = np.random.default_rng(SEED)
    report = {"primary": args.primary, "run_dirs": names, "missing_runs": missing,
              "n_common_problems": len(keys), "seed": SEED, "bootstrap_reps": B}

    def table(cfgs, field):
        rows = {}
        for c in cfgs:
            if c in present:
                rows[c] = [acc(hits(present[c], keys, field, k)) for k in KS]
        return rows

    # ------------------------------------------------------------------ RQ4
    rq4 = {"exact": table(["baseline", "rerank_only", "augment_only", "full"], "after_exact_rank"),
           "base": table(["baseline", "rerank_only", "augment_only", "full"], "after_base_rank"),
           "paper_table7_exact": PAPER["table7"], "tests": {}}
    if "baseline" in present:
        for c in ("rerank_only", "augment_only", "full"):
            if c in present:
                rq4["tests"][f"baseline_vs_{c}"] = {
                    "exact": compare(present["baseline"], present[c], keys, "after_exact_rank", rng, groups),
                    "base": compare(present["baseline"], present[c], keys, "after_base_rank", rng, groups)}
    for c1, c2 in (("rerank_only", "full"), ("augment_only", "full"), ("rerank_only", "augment_only")):
        if c1 in present and c2 in present:
            rq4["tests"][f"{c1}_vs_{c2}"] = {"exact": compare(present[c1], present[c2], keys, "after_exact_rank", rng, groups)}
    if all(c in present for c in ("baseline", "rerank_only", "augment_only", "full")):
        inter = {}
        for field in ("after_exact_rank", "after_base_rank"):
            for k in KS:
                h = {c: hits(present[c], keys, field, k).astype(float) for c in ("baseline", "rerank_only", "augment_only", "full")}
                g_r, g_a, g_f = (h["rerank_only"] - h["baseline"]), (h["augment_only"] - h["baseline"]), (h["full"] - h["baseline"])
                inter_vec = g_f - g_r - g_a                      # per-problem interaction contrast
                idx = rng.integers(0, len(keys), size=(B, len(keys)))
                ci = np.percentile(inter_vec[idx].mean(1) * 100, [2.5, 97.5])
                inter[f"{field.split('_')[1]}_top{k}"] = {
                    "gain_rerank_pp": round(g_r.mean() * 100, 1), "gain_augment_pp": round(g_a.mean() * 100, 1),
                    "sum_of_individual_pp": round((g_r.mean() + g_a.mean()) * 100, 1),
                    "gain_full_pp": round(g_f.mean() * 100, 1),
                    "interaction_pp": round(inter_vec.mean() * 100, 1),
                    "interaction_ci95_pp": [round(x, 2) for x in ci]}
        rq4["interaction"] = inter
    # where does the full gain come from? (top-1 exact transitions vs baseline)
    if "full" in present and "baseline" in present:
        b1 = hits(present["baseline"], keys, "after_exact_rank", 1)
        f1 = hits(present["full"], keys, "after_exact_rank", 1)
        src = defaultdict(int)
        for i, x in enumerate(keys):
            if f1[i] and not b1[i]:
                top = present["full"][x]["after"][0] if present["full"][x]["after"] else None
                src["fixed_by_augmented_candidate" if top is not None and top >= 10 and top != 21 else
                    "fixed_by_return_heuristic" if top == 21 else "fixed_by_reranking_existing"] += 1
            if b1[i] and not f1[i]:
                src["broken"] += 1
        by_cat = {}
        for cat in ("Elem", "Param", "User"):
            sel = np.array([(present["full"][x]["cat"] == "builtins" and present["full"][x]["generic"] is False) if cat == "Elem"
                            else (present["full"][x]["cat"] == "builtins" and present["full"][x]["generic"] is not False) if cat == "Param"
                            else present["full"][x]["cat"] != "builtins" for x in keys])
            by_cat[cat] = {"n": int(sel.sum()), **{c: acc(hits(present[c], keys, "after_exact_rank", 1)[sel])
                                                   for c in ("baseline", "rerank_only", "augment_only", "full") if c in present}}
        rq4["top1_gain_sources_full_vs_baseline"] = dict(src)
        rq4["top1_exact_by_category"] = by_cat
    report["rq4"] = rq4

    # ------------------------------------------------------------------ RQ3
    rq3 = {"exact": table(["baseline", "full", "strict_filter", "strict_filter_baseline", "strict_filter_fallback"], "after_exact_rank"),
           "base": table(["baseline", "full", "strict_filter", "strict_filter_baseline", "strict_filter_fallback"], "after_base_rank"),
           "paper_table8_exact": PAPER["table8"], "tests": {}, "rejection": {}}
    for a, b in (("full", "strict_filter"), ("baseline", "strict_filter_baseline"), ("full", "strict_filter_baseline"),
                 ("strict_filter", "strict_filter_fallback")):
        if a in present and b in present:
            rq3["tests"][f"{a}_vs_{b}"] = {"exact": compare(present[a], present[b], keys, "after_exact_rank", rng, groups),
                                           "base": compare(present[a], present[b], keys, "after_base_rank", rng, groups)}
    for c in ("strict_filter", "strict_filter_baseline", "full"):
        if c in present:
            st = [present[c][x]["stats"] or {} for x in keys]
            rq3["rejection"][c] = {
                "problems": len(keys),
                "candidates_total": sum(s.get("n_candidates", 0) for s in st),
                "candidates_with_new_alarm": sum(s.get("n_with_new_alarm", 0) for s in st),
                "candidates_rejected": sum(s.get("n_rejected", 0) for s in st),
                "problems_all_rejected": sum(1 for s in st if s.get("all_rejected")),
                "problems_where_correct_candidate_rejected": sum(
                    1 for x in keys if present["full"][x]["after_exact_rank"] is not None and present[c][x]["after_exact_rank"] is None
                ) if c != "full" and "full" in present else None,
            }
    # disagreement examples
    if "full" in present and "strict_filter" in present:
        ex = []
        for x in keys:
            a, b = present["full"][x], present["strict_filter"][x]
            a1 = a["after_exact_rank"] == 0
            b1 = b["after_exact_rank"] == 0
            if a1 != b1:
                ex.append({"key": x, "expects": a["expects"], "cat": a["cat"],
                           "error_counting_top3": a["after_top5_preds"][:3], "strict_rejection_top3": b["after_top5_preds"][:3],
                           "error_counting_top1_correct": a1, "strict_rejection_top1_correct": b1,
                           "strict_stats": b["stats"]})
        (OUT / "results" / "rq3").mkdir(parents=True, exist_ok=True)
        with open(OUT / "results" / "rq3" / "disagreement_examples.jsonl", "w") as f:
            for e in ex:
                f.write(json.dumps(e) + "\n")
        rq3["n_top1_disagreements"] = len(ex)
        rq3["n_counting_wins"] = sum(1 for e in ex if e["error_counting_top1_correct"])
        rq3["n_rejection_wins"] = sum(1 for e in ex if e["strict_rejection_top1_correct"])
    report["rq3"] = rq3

    for d in ("rq3", "rq4"):
        (OUT / "results" / d).mkdir(parents=True, exist_ok=True)
    with open(OUT / "results" / "analysis.json", "w") as f:
        json.dump(report, f, indent=2, default=float)
    write_markdown(report)
    make_figures(report)
    print(json.dumps({"n": len(keys), "missing": missing, "rq3_exact": rq3["exact"], "rq4_exact": rq4["exact"]}, indent=1))


def write_markdown(r):
    lab = {"baseline": "Tiger baseline", "rerank_only": "Re-ranking only", "augment_only": "Augmentation only",
           "full": "Full TypeCare", "strict_filter": "Strict rejection (in TypeCare)",
           "strict_filter_baseline": "Strict rejection on Tiger order", "strict_filter_fallback": "Strict rejection + fallback (sensitivity)"}
    L = [f"# RQ4 — Re-ranking vs augmentation (Tiger, ManyTypes4Py, n={r['n_common_problems']})", "",
         f"Augmentation diagnostics source: **{r['primary']}**. Missing runs: {r['missing_runs'] or 'none'}", ""]
    for m in ("exact", "base"):
        L += [f"## {m.title()} Match", "", "| Configuration | Top-1 | Top-3 | Top-5 | Paper Table 7 (Exact) |", "|---|---|---|---|---|"]
        for c, v in r["rq4"][m].items():
            p = r["rq4"]["paper_table7_exact"].get(c) if m == "exact" else None
            L.append(f"| {lab[c]} | {v[0]}% | {v[1]}% | {v[2]}% | {'/'.join(map(str, p)) if p else '—'} |")
        L.append("")
    if "interaction" in r["rq4"]:
        L += ["## Interaction (gain over baseline, percentage points)", "",
              "| Metric | ReRank | Augment | Sum | Full | Interaction [95% CI] |", "|---|---|---|---|---|---|"]
        for k, v in r["rq4"]["interaction"].items():
            L.append(f"| {k} | {v['gain_rerank_pp']} | {v['gain_augment_pp']} | {v['sum_of_individual_pp']} | {v['gain_full_pp']} | "
                     f"{v['interaction_pp']} [{v['interaction_ci95_pp'][0]}, {v['interaction_ci95_pp'][1]}] |")
        L.append("")
    L += ["## Paired tests vs baseline (Exact)", "", "| Comparison | k | Δ pp | McNemar p | 95% CI (problem) | 95% CI (project) |", "|---|---|---|---|---|---|"]
    for name, t in r["rq4"]["tests"].items():
        for k, v in t["exact"].items():
            L.append(f"| {name} | {k} | {v['diff_pp']:+} | {fmt_p(v['mcnemar']['p_value'])} | {v['ci95_problem_bootstrap_pp']} | {v['ci95_project_cluster_bootstrap_pp']} |")
    open(OUT / "results" / "rq4" / "rq4_tables.md", "w").write("\n".join(L) + "\n")

    L = [f"# RQ3 — Error counting vs strict rejection (Tiger, n={r['n_common_problems']})", ""]
    L += ["| Metric | Error counting | Strict rejection | Difference | McNemar p | 95% CI (project) |", "|---|---|---|---|---|---|"]
    t = r["rq3"]["tests"].get("full_vs_strict_filter")
    if t:
        for m in ("exact", "base"):
            for k in KS:
                v = t[m][f"top{k}"]
                L.append(f"| {m.title()} Match Top-{k} | {v['a']}% | {v['b']}% | {v['diff_pp']:+} | {fmt_p(v['mcnemar']['p_value'])} | {v['ci95_project_cluster_bootstrap_pp']} |")
    L += ["", "## All filtering variants (Exact)", "", "| Configuration | Top-1 | Top-3 | Top-5 |", "|---|---|---|---|"]
    for c, v in r["rq3"]["exact"].items():
        L.append(f"| {lab[c]} | {v[0]}% | {v[1]}% | {v[2]}% |")
    p = r["rq3"]["paper_table8_exact"]
    L += [f"| *Paper Table 8 Tiger base* | {p['base'][0]}% | {p['base'][1]}% | {p['base'][2]}% |",
          f"| *Paper Table 8 Tiger w/ filter* | {p['with_filter'][0]}% | {p['with_filter'][1]}% | {p['with_filter'][2]}% |",
          "", "## Rejection statistics", "", "```", json.dumps(r["rq3"]["rejection"], indent=1), "```"]
    if "n_top1_disagreements" in r["rq3"]:
        L += ["", f"Top-1 disagreements: {r['rq3']['n_top1_disagreements']} (counting right only: {r['rq3']['n_counting_wins']}, "
                  f"rejection right only: {r['rq3']['n_rejection_wins']}); examples in `disagreement_examples.jsonl`."]
    open(OUT / "results" / "rq3" / "rq3_tables.md", "w").write("\n".join(L) + "\n")


def make_figures(r):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figs = OUT / "figures"
    figs.mkdir(exist_ok=True)
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
    cols = ["#9aa5b1", "#3b82c4", "#e0913a", "#2f9e6b", "#c44e52"]

    def bars(series, labels, paper, title, fname):
        fig, ax = plt.subplots(figsize=(7.2, 3.8))
        w = 0.8 / len(series)
        x = np.arange(3)
        for i, (name, vals) in enumerate(series):
            b = ax.bar(x + (i - (len(series) - 1) / 2) * w, vals, w, label=labels[name], color=cols[i % len(cols)])
            ax.bar_label(b, fmt="%.1f", fontsize=8, padding=1)
            if paper and name in paper:
                ax.scatter(x + (i - (len(series) - 1) / 2) * w, paper[name], marker="_", s=180, color="black", zorder=3)
        ax.set_xticks(x, ["Top-1", "Top-3", "Top-5"])
        lo = min(min(v) for _, v in series)
        ax.set_ylim(max(0, lo - 12), 100)
        ax.set_ylabel("Accuracy (%)")
        ax.set_title(title, fontsize=11)
        ax.legend(frameon=False, fontsize=9, ncol=2, loc="upper left")
        if paper:
            ax.text(0.99, 0.02, "— black tick = paper value", transform=ax.transAxes, ha="right", fontsize=8)
        fig.tight_layout()
        fig.savefig(figs / fname, dpi=200)
        plt.close(fig)

    lab = {"baseline": "Tiger", "rerank_only": "+ReRank", "augment_only": "+Augment", "full": "+TypeCare",
           "strict_filter": "Strict rejection", "strict_filter_baseline": "Filter on Tiger order",
           "strict_filter_fallback": "Rejection+fallback"}
    s = list(r["rq4"]["exact"].items())
    if s:
        bars(s, lab, r["rq4"]["paper_table7_exact"], "RQ4: Exact Match by component (Tiger, ManyTypes4Py)", "rq4_exact.png")
    s = list(r["rq4"]["base"].items())
    if s:
        bars(s, lab, None, "RQ4: Base Match by component", "rq4_base.png")
    s = [(c, v) for c, v in r["rq3"]["exact"].items() if c in ("baseline", "full", "strict_filter", "strict_filter_baseline")]
    if s:
        paper = {"baseline": r["rq3"]["paper_table8_exact"]["base"]}
        bars(s, {**lab, "full": "Error counting (TypeCare)"}, paper, "RQ3: error counting vs strict rejection (Exact)", "rq3_exact.png")


if __name__ == "__main__":
    main()
