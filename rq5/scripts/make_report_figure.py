"""Report version of the RQ5 figure (no built-in title/footnote; the LaTeX caption carries them).
Reads rq5_summary.csv written by rq5_results.py. Usage: python make_report_figure.py path/to/rq5_summary.csv"""
import csv, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rows = list(csv.DictReader(open(sys.argv[1] if len(sys.argv) > 1 else "rq5_summary.csv")))
GROUPS = ["All", "Elementary", "Parametrized", "User-defined"]
style = {
    "All":          dict(color="#3d3d3d", marker="o", linestyle="--"),
    "Elementary":   dict(color="#257de0", marker="s", linestyle="-"),
    "Parametrized": dict(color="#f47230", marker="^", linestyle="-"),
    "User-defined": dict(color="#00b894", marker="D", linestyle="-"),
}
ink, ink2, grid = "#1f1f1f", "#555555", "#e6e6e6"
plt.rcParams.update({"font.size": 9})
fig, axes = plt.subplots(1, 3, figsize=(7, 2.5), sharey=True)
for ax, k in zip(axes, ["1", "3", "5"]):
    for g in GROUPS:
        pts = sorted((r for r in rows if r["group"] == g and r["k"] == k), key=lambda r: int(r["labels_left_pct"]))
        x = [int(r["labels_left_pct"]) for r in pts]
        ax.errorbar(x, [float(r["gain_mean"]) for r in pts], yerr=[float(r["gain_sd"]) for r in pts],
                    linewidth=1.6, markersize=5, capsize=2, elinewidth=0.8,
                    markeredgecolor="white", markeredgewidth=1, label=g, **style[g])
    ax.axhline(0, color=ink2, linewidth=0.6)
    ax.set_title(f"Top-{k}", color=ink, fontsize=9.5, loc="left")
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlim(-6, 106)
    ax.set_xlabel("Labels left (%)", color=ink2)
    ax.grid(axis="y", color=grid, linewidth=0.6)
    ax.tick_params(colors=ink2, labelsize=8)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    for s in ("left", "bottom"): ax.spines[s].set_color(grid)
axes[0].set_ylabel("Gain (pp)", color=ink2)
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.0), fontsize=8.5)
fig.tight_layout(rect=(0, 0, 1, 0.9))
for ext in ("pdf", "png"):
    fig.savefig(f"rq5_gain_report.{ext}", dpi=300)
print("wrote rq5_gain_report.pdf/.png")
