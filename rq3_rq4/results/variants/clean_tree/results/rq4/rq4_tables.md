# RQ4 — Re-ranking vs augmentation (Tiger, ManyTypes4Py, n=2687)

Augmentation diagnostics source: **cached**. Missing runs: ['strict_filter_fallback_cached']

## Exact Match

| Configuration | Top-1 | Top-3 | Top-5 | Paper Table 7 (Exact) |
|---|---|---|---|---|
| Tiger baseline | 67.8% | 78.0% | 80.2% | 67.8/78.0/80.2 |
| Re-ranking only | 76.8% | 81.7% | 82.3% | 76.7/81.6/82.2 |
| Augmentation only | 76.5% | 85.9% | 87.3% | 75.5/83.5/84.8 |
| Full TypeCare | 79.4% | 85.2% | 86.8% | 78.1/83.7/85.0 |

## Base Match

| Configuration | Top-1 | Top-3 | Top-5 | Paper Table 7 (Exact) |
|---|---|---|---|---|
| Tiger baseline | 75.8% | 85.5% | 88.0% | — |
| Re-ranking only | 82.3% | 88.1% | 89.3% | — |
| Augmentation only | 80.8% | 88.4% | 91.9% | — |
| Full TypeCare | 83.8% | 90.3% | 92.0% | — |

## Interaction (gain over baseline, percentage points)

| Metric | ReRank | Augment | Sum | Full | Interaction [95% CI] |
|---|---|---|---|---|---|
| exact_top1 | 9.0 | 8.7 | 17.7 | 11.6 | -6.1 [-7.44, -4.65] |
| exact_top3 | 3.8 | 7.9 | 11.7 | 7.3 | -4.4 [-5.36, -3.5] |
| exact_top5 | 2.1 | 7.1 | 9.3 | 6.6 | -2.7 [-3.39, -2.01] |
| base_top1 | 6.5 | 4.9 | 11.5 | 8.0 | -3.4 [-4.76, -2.05] |
| base_top3 | 2.6 | 2.9 | 5.6 | 4.8 | -0.8 [-1.75, 0.22] |
| base_top5 | 1.3 | 3.9 | 5.2 | 3.9 | -1.3 [-1.9, -0.63] |

## Paired tests vs baseline (Exact)

| Comparison | k | Δ pp | McNemar p | 95% CI (problem) | 95% CI (project) |
|---|---|---|---|---|---|
| baseline_vs_rerank_only | top1 | +9.0 | <0.001 | [7.74, 10.31] | [7.37, 10.7] |
| baseline_vs_rerank_only | top3 | +3.7 | <0.001 | [2.94, 4.58] | [2.63, 4.92] |
| baseline_vs_rerank_only | top5 | +2.1 | <0.001 | [1.53, 2.75] | [1.36, 3.0] |
| baseline_vs_augment_only | top1 | +8.7 | <0.001 | [7.15, 10.2] | [6.55, 10.79] |
| baseline_vs_augment_only | top3 | +7.9 | <0.001 | [6.81, 9.08] | [6.37, 9.53] |
| baseline_vs_augment_only | top5 | +7.1 | <0.001 | [6.14, 8.15] | [5.77, 8.57] |
| baseline_vs_full | top1 | +11.6 | <0.001 | [10.23, 13.06] | [9.87, 13.45] |
| baseline_vs_full | top3 | +7.2 | <0.001 | [6.21, 8.34] | [5.91, 8.65] |
| baseline_vs_full | top5 | +6.6 | <0.001 | [5.62, 7.59] | [5.37, 7.86] |
| rerank_only_vs_full | top1 | +2.6 | <0.001 | [1.94, 3.31] | [1.85, 3.43] |
| rerank_only_vs_full | top3 | +3.5 | <0.001 | [2.75, 4.24] | [2.66, 4.43] |
| rerank_only_vs_full | top5 | +4.5 | <0.001 | [3.72, 5.25] | [3.54, 5.48] |
| augment_only_vs_full | top1 | +2.9 | <0.001 | [1.64, 4.28] | [1.32, 4.62] |
| augment_only_vs_full | top3 | -0.7 | 0.176 | [-1.6, 0.26] | [-1.83, 0.45] |
| augment_only_vs_full | top5 | -0.5 | 0.163 | [-1.27, 0.19] | [-1.53, 0.37] |
| rerank_only_vs_augment_only | top1 | -0.3 | 0.697 | [-1.82, 1.15] | [-2.25, 1.55] |
| rerank_only_vs_augment_only | top3 | +4.2 | <0.001 | [3.01, 5.36] | [2.7, 5.64] |
| rerank_only_vs_augment_only | top5 | +5.0 | <0.001 | [3.98, 6.07] | [3.72, 6.38] |
