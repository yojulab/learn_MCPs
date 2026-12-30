"""Beginner demo: Minimal MCP JSON-RPC 2.0 in-memory server & client."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.env_config import print_report, seed_everything
from shared.lecture_data import load_mcp_workspace_root


def handle_rpc(request: dict[str, Any]) -> dict[str, Any]:
    """Handle initialize, tools/list, and tools/call JSON-RPC 2.0 requests."""
    req_id = request.get("id")
    method = request.get("method")
    params = request.get("params", {})

    if method == "initialize":
        result = {"protocolVersion": "2024-11-05", "serverInfo": {"name": "mini-mcp", "version": "0.1.0"}}
    elif method == "tools/list":
        result = {"tools": [{"name": "count_chars", "description": "문자 수 계산"}]}
    elif method == "tools/call" and params.get("name") == "count_chars":
        text = str(params.get("arguments", {}).get("text", ""))
        result = {"content": [{"type": "text", "text": str(len(text))}]}
    else:
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}

    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def run_beginner() -> dict[str, Any]:
    """Send initialize, tools/list, and tools/call to the minimal MCP server."""
    seed_everything(42)
    ws = load_mcp_workspace_root()
    init_res = handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    list_res = handle_rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    call_res = handle_rpc(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "count_chars", "arguments": {"text": "Hello MCP"}},
        }
    )
    return {
        "protocol_version": init_res["result"]["protocolVersion"],
        "tools_count": len(list_res["result"]["tools"]),
        "char_count": int(call_res["result"]["content"][0]["text"]),
        "workspace_files": sorted(p.name for p in ws.iterdir() if p.is_file()),
    }


if __name__ == "__main__":
    print_report("ch03_beginner", run_beginner())
