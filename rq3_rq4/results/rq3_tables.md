# RQ3 — Error counting vs strict rejection (Tiger, n=2687)

| Metric | Error counting | Strict rejection | Difference | McNemar p | 95% CI (project) |
|---|---|---|---|---|---|
| Exact Match Top-1 | 80.3% | 75.8% | -4.5 | <0.001 | [-5.82, -3.21] |
| Exact Match Top-3 | 85.9% | 79.1% | -6.8 | <0.001 | [-8.28, -5.38] |
| Exact Match Top-5 | 87.5% | 79.3% | -8.2 | <0.001 | [-9.89, -6.66] |
| Base Match Top-1 | 84.5% | 79.7% | -4.8 | <0.001 | [-6.21, -3.59] |
| Base Match Top-3 | 90.4% | 83.0% | -7.4 | <0.001 | [-8.91, -6.05] |
| Base Match Top-5 | 92.3% | 83.2% | -9.1 | <0.001 | [-10.76, -7.59] |

## All filtering variants (Exact)

| Configuration | Top-1 | Top-3 | Top-5 |
|---|---|---|---|
| Tiger baseline | 67.8% | 78.0% | 80.2% |
| Full TypeCare | 80.3% | 85.9% | 87.5% |
| Strict rejection (in TypeCare) | 75.8% | 79.1% | 79.3% |
| Strict rejection on Tiger order | 72.0% | 76.7% | 77.1% |
| Strict rejection + fallback (sensitivity) | 80.3% | 84.1% | 84.8% |
| *Paper Table 8 Tiger base* | 67.8% | 78.0% | 80.2% |
| *Paper Table 8 Tiger w/ filter* | 71.7% | 75.0% | 75.3% |

## Rejection statistics

```
{
 "strict_filter": {
  "problems": 2687,
  "candidates_total": 27451,
  "candidates_with_new_alarm": 21566,
  "candidates_rejected": 21566,
  "problems_all_rejected": 289,
  "problems_where_correct_candidate_rejected": 287
 },
 "strict_filter_baseline": {
  "problems": 2687,
  "candidates_total": 25567,
  "candidates_with_new_alarm": 20221,
  "candidates_rejected": 20221,
  "problems_all_rejected": 323,
  "problems_where_correct_candidate_rejected": 345
 },
 "full": {
  "problems": 2687,
  "candidates_total": 27451,
  "candidates_with_new_alarm": 21566,
  "candidates_rejected": 0,
  "problems_all_rejected": 0,
  "problems_where_correct_candidate_rejected": null
 }
}
```

Top-1 disagreements: 136 (counting right only: 128, rejection right only: 8); examples in `disagreement_examples.jsonl`.
