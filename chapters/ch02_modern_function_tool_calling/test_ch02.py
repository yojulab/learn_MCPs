"""Tests for ch02_modern_function_tool_calling."""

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


def test_beginner_schema_export():
    mod = _load("01_beginner.py")
    res = mod.run_beginner()
    assert isinstance(res, dict)
    assert "city" in res["tool_schema"]["parameters"]["properties"]
    assert res["call_result"]["city"] == "Seoul"


def test_expert_retry_and_idempotency():
    mod = _load("02_expert.py")
    res = mod.run_expert()
    assert isinstance(res, dict)
    assert res["schema_count"] == 3
    assert res["unknown_tool_blocked"] is True
    assert res["recovered_on_step2"] is True
    assert res["duplicate_prevented"] is True
    assert res["actual_refund_executions"] == 1
    assert res["metrics_loaded_ok"] is True
    assert (REPO_ROOT / "data/outputs/ch02_tool_calling.json").is_file()
