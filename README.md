# Replicating and extending TypeCare (CS 520, Fall 2026)

Team Bit by Bit: Aparajita De, Naina Singh, Niharika Elangovan, Vidhika Tiwari.

We replicate **"TypeCare: Boosting Python Type Inference Models via Context-Aware Re-Ranking and Augmentation"** (Wonseok Oh and Hakjoo Oh, ICSE 2026; authors' code: <https://github.com/kupl/TypeCare>, release `v1.0.2`) on the ManyTypes4Py test set (2,687 problems, 841 projects) with the **Tiger** model, and extend it with two new questions.

## Research questions and answers

| RQ | Question | Answer | Folder |
|---|---|---|---|
| RQ1 | Does TypeCare make Tiger right more often? | Yes: top-1 67.8% to 80.3% (paper: 78.1%). We are 2.2 points above the paper. | [`rq1_rq2/`](rq1_rq2/) |
| RQ2 | Does it help more on hard types? | Yes: gain +4.4 (elementary), +12.8 (parametrized), +26.4 (user-defined). | [`rq1_rq2/`](rq1_rq2/) |
| RQ3 | Is counting errors better than discarding guesses that cause errors? | Yes, by 4.5 to 8.2 points. | [`rq3_rq4/`](rq3_rq4/) |
| RQ4 | What do re-ranking and adding guesses each give? | +9.4 and +11.0 alone, +12.5 together (they overlap). | [`rq3_rq4/`](rq3_rq4/) |
| RQ5 (new) | Does it help less when a project has fewer type labels? | Only when almost all are gone: keeps 97% of its gain with 25% of labels, loses about 40% with none. | [`rq5/`](rq5/) |
| RQ6 (new) | Does it still help with mypy instead of pyright? | Yes, about half as much: +6.5 points top-1 against +12.5. | [`rq6/`](rq6/) |

## Main result (exact match, 2,687 problems)

| | Top-1 | Top-3 | Top-5 |
|---|---|---|---|
| Tiger alone | 67.8% | 78.0% | 80.2% |
| + TypeCare, paper (Table 3) | 78.1% | 83.7% | 85.0% |
| + TypeCare, our rerun | 80.3% | 85.7% | 87.4% |

Our numbers are about 2 points above the paper's (paired McNemar p = 1.8e-9, so not chance). The pyright version does not explain it; leftover files in the released dataset explain about 0.9 points. Details in `rq3_rq4/README.md`.

## Where to find what

| To reproduce | Go to |
|---|---|
| Install the authors' code, download the data, set up an environment | [`SETUP.md`](SETUP.md) (do this first) |
| RQ1, RQ2 (Tables 1 and 3 of the report) | [`rq1_rq2/README.md`](rq1_rq2/README.md) |
| RQ3, RQ4 (Tables 2, 4, 5) | [`rq3_rq4/README.md`](rq3_rq4/README.md) |
| RQ5 (Figure 1, Tables 7 and 8) | [`rq5/README.md`](rq5/README.md) |
| RQ6 (Table 9) | [`rq6/README.md`](rq6/README.md) |
| Who did what | [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md) |

Each RQ folder has its own README with exact commands, the patch to the authors' code, the analysis scripts, and the small result files behind each table and figure. Different RQs were run in different environments (Python and pyright versions); each README and `SETUP.md` say which.
