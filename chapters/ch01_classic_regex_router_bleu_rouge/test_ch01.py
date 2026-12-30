"""Tests for ch01_classic_regex_router_bleu_rouge."""

from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).parent
REPO_ROOT = HERE.parents[1]


def _load(filename: str):
    import sys

    mod_name = f"{HERE.name}_{filename.replace('.py', '')}"
    spec = importlib.util.spec_from_file_location(mod_name, HERE / filename)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_beginner_router_and_bleu1():
    mod = _load("01_beginner.py")
    res = mod.run_beginner()
    assert isinstance(res, dict)
    assert res["dataset_size"] == 20
    assert res["missed_second_intent"] is True
    assert res["bleu1_exact"] == 1.0
    assert res["bleu1_paraphrase"] < 0.3


def test_expert_compound_failures_and_blind_spot():
    mod = _load("02_expert.py")
    res = mod.run_expert()
    assert isinstance(res, dict)
    assert res["dataset_size"] == 20
    assert res["router"]["compound_failures"] >= 6
    assert res["bleu4_exact"] > res["bleu4_paraphrase"]
    assert res["bleu4_short_bp"] < 0.5
    assert res["paraphrase_blind_spot_gap"] > 0.7
    assert res["perplexity_confident"] < res["perplexity_uncertain"]
    assert (REPO_ROOT / "data/outputs/ch01_classic_eval.json").is_file()
