"""Tests for ch03_modern_mcp_jsonrpc_server_client."""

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


def test_beginner_mcp_handshake_and_tool():
    mod = _load("01_beginner.py")
    res = mod.run_beginner()
    assert isinstance(res, dict)
    assert res["protocol_version"] == "2024-11-05"
    assert res["tools_count"] == 1
    assert res["char_count"] == len("Hello MCP")
    assert "policy_handbook.md" in res["workspace_files"]
    assert "metrics_q4.json" in res["workspace_files"]


def test_expert_resource_read_and_traversal_blocked():
    mod = _load("02_expert.py")
    res = mod.run_expert()
    assert isinstance(res, dict)
    assert res["tools_count"] == 2
    assert res["resource_read_ok"] is True
    assert res["metrics_q4_quarter"] == "2026-Q4"
    assert res["traversal_blocked"] is True
    assert res["abs_traversal_blocked"] is True
    assert res["unknown_method_code"] == -32601
    assert (REPO_ROOT / "data/outputs/ch03_mcp_session.json").is_file()
