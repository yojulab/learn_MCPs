"""Tests for ch04_modern_llm_judge_langfuse_tracing."""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

HERE = Path(__file__).parent


def _load(filename: str):
    import sys
    mod_name = f"{HERE.name}_{filename.replace(".py", "")}"
    spec = importlib.util.spec_from_file_location(mod_name, HERE / filename)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_beginner_trace_id_and_debias():
    mod = _load("01_beginner.py")
    res = mod.run_beginner()
    assert isinstance(res, dict)
    assert re.fullmatch(r"[0-9a-f]{32}", res["trace_id"])
    assert res["consistent_win"] == "A"
    assert res["position_biased_tie"] == "tie"


def test_expert_kappa_and_trace_propagation():
    mod = _load("02_expert.py")
    res = mod.run_expert()
    assert isinstance(res, dict)
    assert re.fullmatch(r"[0-9a-f]{32}", res["trace_id"])
    assert res["single_trace_propagated"] is True
    assert res["total_spans"] == 6
    assert res["child_spans_linked"] == 5
    assert res["swap_inconsistent_count"] == 1
    assert res["cohens_kappa"] >= 0.8
