# RQ4 — Re-ranking vs augmentation (Tiger, ManyTypes4Py, n=2687)

Augmentation diagnostics source: **pyright390**. Missing runs: none

## Exact Match

| Configuration | Top-1 | Top-3 | Top-5 | Paper Table 7 (Exact) |
|---|---|---|---|---|
| Tiger baseline | 67.8% | 78.0% | 80.2% | 67.8/78.0/80.2 |
| Re-ranking only | 77.2% | 81.7% | 82.3% | 76.7/81.6/82.2 |
| Augmentation only | 78.8% | 87.5% | 88.8% | 75.5/83.5/84.8 |
| Full TypeCare | 80.2% | 85.8% | 87.5% | 78.1/83.7/85.0 |

## Base Match

| Configuration | Top-1 | Top-3 | Top-5 | Paper Table 7 (Exact) |
|---|---|---|---|---|
| Tiger baseline | 75.8% | 85.5% | 88.0% | — |
| Re-ranking only | 82.7% | 88.1% | 89.3% | — |
| Augmentation only | 81.7% | 88.9% | 92.6% | — |
| Full TypeCare | 84.5% | 90.4% | 92.3% | — |

## Interaction (gain over baseline, percentage points)

| Metric | ReRank | Augment | Sum | Full | Interaction [95% CI] |
|---|---|---|---|---|---|
| exact_top1 | 9.4 | 11.0 | 20.4 | 12.4 | -8.0 [-9.42, -6.55] |
| exact_top3 | 3.8 | 9.6 | 13.3 | 7.9 | -5.5 [-6.44, -4.5] |
| exact_top5 | 2.1 | 8.6 | 10.7 | 7.4 | -3.3 [-4.09, -2.64] |
| base_top1 | 6.9 | 5.9 | 12.8 | 8.7 | -4.1 [-5.51, -2.64] |
| base_top3 | 2.6 | 3.5 | 6.1 | 4.9 | -1.2 [-2.23, -0.11] |
| base_top5 | 1.3 | 4.6 | 5.9 | 4.3 | -1.6 [-2.27, -0.93] |

## Paired tests vs baseline (Exact)

| Comparison | k | Δ pp | McNemar p | 95% CI (problem) | 95% CI (project) |
|---|---|---|---|---|---|
| baseline_vs_rerank_only | top1 | +9.4 | <0.001 | [8.08, 10.68] | [7.73, 11.1] |
| baseline_vs_rerank_only | top3 | +3.7 | <0.001 | [2.94, 4.58] | [2.63, 4.92] |
| baseline_vs_rerank_only | top5 | +2.1 | <0.001 | [1.53, 2.75] | [1.36, 3.0] |
| baseline_vs_augment_only | top1 | +11.0 | <0.001 | [9.45, 12.58] | [8.85, 13.15] |
| baseline_vs_augment_only | top3 | +9.5 | <0.001 | [8.37, 10.79] | [7.81, 11.35] |
| baseline_vs_augment_only | top5 | +8.6 | <0.001 | [7.52, 9.68] | [7.1, 10.15] |
| baseline_vs_full | top1 | +12.4 | <0.001 | [11.05, 13.88] | [10.67, 14.26] |
| baseline_vs_full | top3 | +7.8 | <0.001 | [6.77, 9.01] | [6.43, 9.31] |
| baseline_vs_full | top5 | +7.3 | <0.001 | [6.36, 8.41] | [6.07, 8.72] |
| rerank_only_vs_full | top1 | +3.0 | <0.001 | [2.34, 3.76] | [2.25, 3.93] |
| rerank_only_vs_full | top3 | +4.1 | <0.001 | [3.35, 4.88] | [3.18, 5.09] |
| rerank_only_vs_full | top5 | +5.2 | <0.001 | [4.43, 6.1] | [4.21, 6.36] |
| augment_only_vs_full | top1 | +1.4 | 0.046 | [0.07, 2.79] | [-0.26, 3.16] |
| augment_only_vs_full | top3 | -1.7 | <0.001 | [-2.64, -0.78] | [-2.96, -0.49] |
| augment_only_vs_full | top5 | -1.3 | 0.001 | [-1.94, -0.52] | [-2.25, -0.26] |
| rerank_only_vs_augment_only | top1 | +1.6 | 0.039 | [0.11, 3.13] | [-0.31, 3.54] |
| rerank_only_vs_augment_only | top3 | +5.8 | <0.001 | [4.65, 7.03] | [4.22, 7.36] |
| rerank_only_vs_augment_only | top5 | +6.5 | <0.001 | [5.4, 7.59] | [5.07, 7.9] |
