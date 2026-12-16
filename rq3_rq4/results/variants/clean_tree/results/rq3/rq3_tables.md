# RQ3 — Error counting vs strict rejection (Tiger, n=2687)

| Metric | Error counting | Strict rejection | Difference | McNemar p | 95% CI (project) |
|---|---|---|---|---|---|
| Exact Match Top-1 | 79.4% | 75.1% | -4.3 | <0.001 | [-5.62, -3.05] |
| Exact Match Top-3 | 85.2% | 78.8% | -6.4 | <0.001 | [-7.94, -5.07] |
| Exact Match Top-5 | 86.8% | 79.1% | -7.7 | <0.001 | [-9.29, -6.12] |
| Base Match Top-1 | 83.8% | 79.2% | -4.6 | <0.001 | [-6.05, -3.45] |
| Base Match Top-3 | 90.3% | 82.8% | -7.5 | <0.001 | [-8.94, -6.1] |
| Base Match Top-5 | 92.0% | 83.1% | -8.9 | <0.001 | [-10.48, -7.37] |

## All filtering variants (Exact)

| Configuration | Top-1 | Top-3 | Top-5 |
|---|---|---|---|
| Tiger baseline | 67.8% | 78.0% | 80.2% |
| Full TypeCare | 79.4% | 85.2% | 86.8% |
| Strict rejection (in TypeCare) | 75.1% | 78.8% | 79.1% |
| Strict rejection on Tiger order | 72.0% | 76.7% | 77.1% |
| *Paper Table 8 Tiger base* | 67.8% | 78.0% | 80.2% |
| *Paper Table 8 Tiger w/ filter* | 71.7% | 75.0% | 75.3% |

## Rejection statistics

```
{
 "strict_filter": {
  "problems": 2687,
  "candidates_total": 27355,
  "candidates_with_new_alarm": 21497,
  "candidates_rejected": 21497,
  "problems_all_rejected": 292,
  "problems_where_correct_candidate_rejected": 265
 },
 "strict_filter_baseline": {
  "problems": 2687,
  "candidates_total": 25567,
  "candidates_with_new_alarm": 20221,
  "candidates_rejected": 20221,
  "problems_all_rejected": 323,
  "problems_where_correct_candidate_rejected": 317
 },
 "full": {
  "problems": 2687,
  "candidates_total": 27355,
  "candidates_with_new_alarm": 21497,
  "candidates_rejected": 0,
  "problems_all_rejected": 0,
  "problems_where_correct_candidate_rejected": null
 }
}
```

Top-1 disagreements: 131 (counting right only: 123, rejection right only: 8); examples in `disagreement_examples.jsonl`.
