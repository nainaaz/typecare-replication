"""RQ5 results: how much does TypeCare help when project labels are hidden?

Reads the 11 result files output/tiger_result_hide{P}_seed{S}.pkl written by the
RQ5 runs and produces, in the folder rq5_out/:
  - rq5_runs.csv     one row per run x type group x k (before/after/gain)
  - rq5_summary.csv  one row per hide level x type group x k (mean and SD over seeds)
  - rq5_gain.png     the RQ5 figure (also rq5_gain.pdf for the report)

Run it from the TypeCare project folder on COOK, with the same environment as
the RQ5 jobs (the .pkl files need TypeCare's own classes to load):

    module load llm-r580/2026.09
    export PYTHONPATH="$PWD/TypeT5/src:/nfs/cook-home/aparajitade/typecare-packages"
    python rq5_results.py

Metrics follow TypeCare's own evaluation (evaluation/eval.py, calc_*_top_k):
a problem counts as top-k correct if one of its first k solutions is in
correct_num_list, and the denominator is every problem in the run.
Gain = after% - before%, in percentage points.
"""
import csv
import pickle
import re
import statistics
import sys
from pathlib import Path
import __main__
import analysis.run as typecare_run

OUTPUT_DIR = Path("output")
RESULT_DIR = Path("rq5_out")
HIDE_LEVELS = [0, 25, 50, 75, 100]
KS = [1, 3, 5]
GROUPS = ["All", "Elementary", "Parametrized", "User-defined"]
FILE_RE = re.compile(r"tiger_result_hide(\d+)_seed(\d+)\.pkl$")


def group_of(problem):
    # Same split as ProblemList.return_categorized_top_k
    if problem.cat == "builtins":
        return "Elementary" if problem.generic is False else "Parametrized"
    return "User-defined"


def top_k_rate(problems, which, k):
    """Share of problems whose first k before/after solutions include a correct one."""
    if not problems:
        return float("nan")
    hits = 0
    for p in problems:
        solutions = p.before_solutions if which == "before" else p.after_solutions
        if any(s in p.correct_num_list for s in solutions[:k]):
            hits += 1
    return 100.0 * hits / len(problems)


def load_runs():
    for name, obj in vars(typecare_run).items():
        if isinstance(obj, type) and not hasattr(__main__, name):
            setattr(__main__, name, obj)
    runs = {}
    for path in sorted(OUTPUT_DIR.glob("tiger_result_hide*_seed*.pkl")):
        m = FILE_RE.search(path.name)
        if not m:
            continue
        hide, seed = int(m.group(1)), int(m.group(2))
        with open(path, "rb") as f:
            analysis = pickle.load(f)
        runs[(hide, seed)] = analysis.problem_list.get_problem_list()
        print(f"loaded {path.name}: {len(runs[(hide, seed)])} problems")
    if not runs:
        sys.exit(f"No result files found in {OUTPUT_DIR}/. Run this from the project folder.")
    return runs


def per_run_rows(runs):
    rows = []
    for (hide, seed), problems in sorted(runs.items()):
        by_group = {"All": problems}
        for g in GROUPS[1:]:
            by_group[g] = [p for p in problems if group_of(p) == g]
        for g in GROUPS:
            for k in KS:
                before = top_k_rate(by_group[g], "before", k)
                after = top_k_rate(by_group[g], "after", k)
                rows.append({
                    "hide_pct": hide, "labels_left_pct": 100 - hide, "seed": seed,
                    "group": g, "n": len(by_group[g]), "k": k,
                    "before_pct": round(before, 2), "after_pct": round(after, 2),
                    "gain_pts": round(after - before, 2),
                })
    return rows


def summarize(rows):
    summary = []
    for hide in HIDE_LEVELS:
        for g in GROUPS:
            for k in KS:
                sel = [r for r in rows if r["hide_pct"] == hide and r["group"] == g and r["k"] == k]
                if not sel:
                    continue
                gains = [r["gain_pts"] for r in sel]
                afters = [r["after_pct"] for r in sel]
                summary.append({
                    "hide_pct": hide, "labels_left_pct": 100 - hide, "group": g, "k": k,
                    "n_seeds": len(sel), "n_problems": sel[0]["n"],
                    "before_pct": sel[0]["before_pct"],
                    "after_mean": round(statistics.mean(afters), 2),
                    "gain_mean": round(statistics.mean(gains), 2),
                    "gain_sd": round(statistics.stdev(gains), 2) if len(gains) > 1 else 0.0,
                })
    return summary


def check_before_is_constant(rows):
    # Tiger's own ranking never changes with hiding, so "before" must be identical in every run.
    seen = {}
    for r in rows:
        key = (r["group"], r["k"])
        seen.setdefault(key, set()).add(r["before_pct"])
    bad = {k: v for k, v in seen.items() if len(v) > 1}
    if bad:
        print("WARNING: 'before' differs between runs (it should not):", bad)
    else:
        print("check: 'before' (Tiger alone) is identical in every run - OK")


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {path}")


def print_table(summary):
    print("\nTop-1 gain from TypeCare (percentage points; mean ± SD over seeds)")
    print(f"{'labels left':>12} | " + " | ".join(f"{g:>16}" for g in GROUPS))
    for hide in HIDE_LEVELS:
        cells = []
        for g in GROUPS:
            s = next((s for s in summary if s["hide_pct"] == hide and s["group"] == g and s["k"] == 1), None)
            if s is None:
                cells.append(f"{'missing':>16}")
            elif s["n_seeds"] > 1:
                cells.append(f"{s['gain_mean']:>+9.1f} ± {s['gain_sd']:<4.1f}")
            else:
                cells.append(f"{s['gain_mean']:>+9.1f}       ")
        print(f"{100 - hide:>11}% | " + " | ".join(cells))


def plot(summary, n_problems):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not available - skipped the figure (the CSVs are written).")
        return

    # "All" in neutral ink; the three type groups in the default categorical order
    # (blue, orange, aqua - validated colorblind-safe). Each line also has its own
    # marker shape and a shared legend, so identity never rests on color alone.
    style = {
        "All":          dict(color="#3d3d3d", marker="o", linestyle="--"),
        "Elementary":   dict(color="#257de0", marker="s", linestyle="-"),
        "Parametrized": dict(color="#f47230", marker="^", linestyle="-"),
        "User-defined": dict(color="#00b894", marker="D", linestyle="-"),
    }
    ink, ink2, grid = "#1f1f1f", "#6b6b6b", "#e6e6e6"

    fig, axes = plt.subplots(1, len(KS), figsize=(12, 4.2), sharey=True)
    for ax, k in zip(axes, KS):
        for g in GROUPS:
            pts = sorted(
                (s for s in summary if s["group"] == g and s["k"] == k),
                key=lambda s: s["labels_left_pct"],
            )
            if not pts:
                continue
            x = [s["labels_left_pct"] for s in pts]
            y = [s["gain_mean"] for s in pts]
            err = [s["gain_sd"] for s in pts]
            ax.errorbar(x, y, yerr=err, linewidth=2, markersize=7, capsize=3,
                        elinewidth=1, markeredgecolor="white", markeredgewidth=1.5,
                        label=g, **style[g])
        ax.axhline(0, color=ink2, linewidth=0.8)
        ax.set_title(f"Top-{k}", color=ink, fontsize=11, loc="left")
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.set_xlim(-5, 105)
        ax.set_xlabel("Project type labels left (%)", color=ink2)
        ax.grid(axis="y", color=grid, linewidth=0.8)
        ax.tick_params(colors=ink2)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(grid)
    axes[0].set_ylabel("Gain from TypeCare (percentage points)", color=ink2)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, fontsize=9, ncol=len(GROUPS),
               loc="upper left", bbox_to_anchor=(0.01, 0.93))
    fig.suptitle("RQ5: TypeCare's gain over Tiger as project type labels are hidden",
                 color=ink, fontsize=12, x=0.01, ha="left")
    fig.text(0.01, 0.005,
             f"Exact match, ManyTypes4Py test set ({n_problems:,} problems). Points at 25/50/75% are means over "
             "3 seeds; error bars are ±1 SD. 0% and 100% do not depend on the seed.",
             color=ink2, fontsize=8, ha="left", va="bottom")
    fig.tight_layout(rect=(0, 0.05, 1, 0.89))
    for ext in ("png", "pdf"):
        out = RESULT_DIR / f"rq5_gain.{ext}"
        fig.savefig(out, dpi=200)
        print(f"wrote {out}")


def main():
    RESULT_DIR.mkdir(exist_ok=True)
    runs = load_runs()
    expected = {(0, 0), (100, 0)} | {(p, s) for p in (25, 50, 75) for s in (1, 2, 3)}
    missing = sorted(expected - set(runs))
    if missing:
        print("WARNING: missing runs (hide, seed):", missing)
    rows = per_run_rows(runs)
    check_before_is_constant(rows)
    summary = summarize(rows)
    write_csv(RESULT_DIR / "rq5_runs.csv", rows)
    write_csv(RESULT_DIR / "rq5_summary.csv", summary)
    print_table(summary)
    plot(summary, len(next(iter(runs.values()))))


if __name__ == "__main__":
    main()
