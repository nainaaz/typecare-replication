"""Focused tests for the RQ3 / RQ4 experiment modes in run/rerank.py.

They exercise the real rerank()/check_var_change() code paths. Only two external
dependencies are stubbed: the RandomForest type-similarity lookup
(find_top_types_by_tree / fine_type_score) and pyright (we supply cached
candidate diagnostics and enable --reuse-cached-candidates).

Run from the repo root:  python -m pytest -q typecare-experiments/tests
"""
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

import run.rerank as rr  # noqa: E402

ERR = {"file": "/x/repos/p/m.py", "severity": "error", "rule": "reportAttributeAccessIssue",
       "message": 'Cannot access attribute "upper" for class "int"', "range": {}}
WARN = {"file": "/x/repos/p/m.py", "severity": "error", "rule": "reportOperatorIssue",
        "message": "Operator \"+\" not supported", "range": {}}

PREDS = [["int"], ["str"], ["list"], ["bool"]]          # model's top-4, index = original rank


def _alarms(n):
    return [dict(WARN, message=f"m{i}") for i in range(n)]


@pytest.fixture
def env(tmp_path, monkeypatch):
    """Isolated result dir with a cached augmentation candidate ('bytes', 0 alarms)."""
    result_path = tmp_path / "data" / "Tiger" / "p_m" / "foo" / "x"
    result_path.mkdir(parents=True)
    (result_path / "removed.json").write_text(json.dumps({"generalDiagnostics": []}))
    (result_path / "candidate_types.json").write_text(json.dumps([["bytes"]]))
    (result_path / "candidate_0.json").write_text(json.dumps({"generalDiagnostics": []}))

    proj = tmp_path / "repos" / "p"
    proj.mkdir(parents=True)
    (proj / "m.py").write_text("def foo(x):\n    return x\n")
    context_scores = {}
    monkeypatch.setattr(rr, "find_top_types_by_tree", lambda *a, **k: [("bytes", 0.9)])
    monkeypatch.setattr(rr, "fine_type_score", lambda counter, ctx, tctx, var, typ, clf, is_return=False:
                        context_scores.get(typ, 0.0))
    # restore module globals after each test
    saved = {k: getattr(rr, k) for k in ("STATIC_ANALYSIS", "CONTEXT_SCORE", "CONTEXT_CANDIDATE",
                                         "STATIC_CLASSIFICATION", "STRICT_FALLBACK",
                                         "CANDIDATE_OUT_DIR", "REUSE_CACHED_CANDIDATES")}
    yield {"proj": proj, "result_path": result_path, "out": tmp_path / "cand_out", "scores": context_scores}
    for k, v in saved.items():
        setattr(rr, k, v)


def run_mode(env, mode, alarms, fallback="none", preds=PREDS):
    rr.configure(mode, strict_fallback=fallback, candidate_out_dir=env["out"], reuse_cached_candidates=True)
    analysis_results = [_alarms(n) for n in alarms]
    sols, correct = rr.rerank(env["proj"], "m.py", env["result_path"], "foo", ["str"],
                              list(range(len(preds))), analysis_results, [list(p) for p in preds],
                              ["x"], {}, {}, False, None, None, None, None, None)
    return [s.num for s in sols], correct, dict(rr.LAST_STATS)


# ---------------------------------------------------------------- RQ3 -----
def test_error_counting_orders_by_number_of_new_alarms(env):
    # int has 2 alarms, str 0, list 1, bool 3 ; augmentation adds #10 ('bytes', 0 alarms)
    order, _, stats = run_mode(env, "full", [2, 0, 1, 3])
    assert order == [1, 10, 2, 0, 3]          # 0-alarm ties broken by original rank (1 < 10)
    assert stats["n_with_new_alarm"] == 3 and stats["n_rejected"] == 0


def test_error_counting_keeps_candidates_with_alarms(env):
    order, _, _ = run_mode(env, "full", [1, 1, 1, 1])
    assert set(order) == {0, 1, 2, 3, 10}     # nothing is discarded


def test_strict_rejection_discards_every_candidate_with_an_alarm(env):
    order, _, stats = run_mode(env, "strict_filter", [2, 0, 1, 3])
    assert order == [1, 10]
    assert stats["n_rejected"] == 3 and stats["all_rejected"] is False


def test_strict_rejection_preserves_typecare_order_of_survivors(env):
    env["scores"]["bytes"] = 0.8              # context score now prefers the augmented type
    full, _, _ = run_mode(env, "full", [2, 0, 1, 3])
    strict, _, _ = run_mode(env, "strict_filter", [2, 0, 1, 3])
    assert strict == [x for x in full if x in (1, 10)]


def test_empty_candidate_fallback_none_is_the_paper_default(env):
    (env["result_path"] / "candidate_0.json").write_text(json.dumps({"generalDiagnostics": _alarms(1)}))
    order, _, stats = run_mode(env, "strict_filter", [1, 2, 1, 1])
    assert order == [] and stats["all_rejected"] is True and stats["fallback_used"] is False


def test_empty_candidate_fallback_original_is_opt_in(env):
    (env["result_path"] / "candidate_0.json").write_text(json.dumps({"generalDiagnostics": _alarms(1)}))
    full, _, _ = run_mode(env, "full", [1, 2, 1, 1])
    order, _, stats = run_mode(env, "strict_filter", [1, 2, 1, 1], fallback="original")
    assert order == full and stats["fallback_used"] is True


def test_strict_filter_baseline_is_filter_on_model_order(env):
    order, _, _ = run_mode(env, "strict_filter_baseline", [0, 1, 0, 2])
    assert order == [0, 2]


# ---------------------------------------------------------------- RQ4 -----
def test_baseline_mode_is_identity(env):
    order, correct, stats = run_mode(env, "baseline", [2, 0, 1, 3])
    assert order == [0, 1, 2, 3] and correct == [] and stats["n_augmented"] == 0


def test_rerank_only_reorders_without_adding_candidates(env):
    order, _, stats = run_mode(env, "rerank_only", [2, 0, 1, 3])
    assert order == [1, 2, 0, 3]
    assert stats["n_augmented"] == 0 and max(order) < 10


def test_augment_only_adds_candidates_and_keeps_model_order(env):
    order, _, stats = run_mode(env, "augment_only", [2, 0, 1, 3])
    assert order == [10, 0, 1, 2, 3]          # new candidate first, model order untouched
    assert stats["n_augmented"] == 1 and stats["aug_source"] == "cache"


def test_full_typecare_uses_both_components(env):
    order, _, stats = run_mode(env, "full", [2, 0, 1, 3])
    assert 10 in order and order[:2] != [0, 1]
    assert stats["n_augmented"] == 1


def test_augmented_correct_candidate_is_reported(env):
    order, correct, _ = run_mode(env, "full", [2, 0, 1, 3], preds=[["int"], ["list"], ["bool"], ["set"]])
    # expected type is 'str', none of the model candidates; cached augmentation is 'bytes' -> not correct
    assert correct == []


# ---------------------------------------------------------- safety --------
def test_candidate_files_are_not_written_into_data_dir(env):
    before = sorted(p.name for p in env["result_path"].iterdir())
    run_mode(env, "full", [2, 0, 1, 3])
    assert sorted(p.name for p in env["result_path"].iterdir()) == before
    assert (env["out"] / "candidate_types.json").exists() or any(env["out"].rglob("candidate_types.json"))


def test_cache_mismatch_is_not_silently_reused(env, monkeypatch):
    monkeypatch.setattr(rr, "find_top_types_by_tree", lambda *a, **k: [("float", 0.9)])
    monkeypatch.setattr(rr, "Pool", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("pyright needed")))
    with pytest.raises(RuntimeError, match="pyright needed"):
        run_mode(env, "full", [2, 0, 1, 3])
    # the .bak backup of the source must have been restored
    assert (env["proj"] / "m.py").exists() and not (env["proj"] / "m.py.bak").exists()


def test_worker_count_respects_slurm(monkeypatch):
    monkeypatch.delenv("TYPECARE_WORKERS", raising=False)
    monkeypatch.setenv("SLURM_CPUS_PER_TASK", "3")
    assert rr.worker_count() == 3
