"""Expert demo: MCP JSON-RPC 2.0 Server/Client reading real data/mcp_workspace/ files with path-traversal guard."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.env_config import measure_latency, print_report, seed_everything
from shared.lecture_data import load_mcp_workspace_root, save_output_json


class MCPWorkspaceServer:
    """In-memory / stdio-ready MCP JSON-RPC 2.0 server with strict workspace sandboxing."""

    def __init__(self, workspace_root: Path) -> None:
        self.workspace_root = workspace_root.resolve()

    def _safe_resolve(self, relative_path: str) -> Path:
        candidate = (self.workspace_root / relative_path).resolve()
        if not candidate.is_relative_to(self.workspace_root):
            raise PermissionError(f"Path traversal blocked: {relative_path}")
        return candidate

    def handle_json_line(self, line: str) -> str:
        """Stdio transport helper: decode JSON-RPC line and return JSON response line."""
        req = json.loads(line)
        return json.dumps(self.handle(req), ensure_ascii=False)

    def handle(self, req: dict[str, Any]) -> dict[str, Any]:
        req_id = req.get("id")
        if req.get("jsonrpc") != "2.0" or "method" not in req:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32600, "message": "Invalid Request"}}

        method = req["method"]
        params = req.get("params") or {}
        try:
            if method == "initialize":
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {"tools": {}, "resources": {}},
                        "serverInfo": {"name": "learn-mcps-sandbox", "version": "1.0.0"},
                    },
                }

            if method == "tools/list":
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "tools": [
                            {
                                "name": "counting_chars",
                                "description": "Count characters and non-space chars in text",
                                "inputSchema": {
                                    "type": "object",
                                    "properties": {"text": {"type": "string"}},
                                    "required": ["text"],
                                },
                            },
                            {
                                "name": "read_workspace_file",
                                "description": "Safely read a UTF-8 file inside the workspace",
                                "inputSchema": {
                                    "type": "object",
                                    "properties": {"path": {"type": "string"}},
                                    "required": ["path"],
                                },
                            },
                        ]
                    },
                }

            if method == "tools/call":
                name = params.get("name")
                args = params.get("arguments") or {}
                if name == "counting_chars":
                    text = str(args.get("text", ""))
                    return {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": json.dumps(
                                        {"total": len(text), "no_space": len(text.replace(" ", ""))}
                                    ),
                                }
                            ]
                        },
                    }
                if name == "read_workspace_file":
                    target = self._safe_resolve(str(args.get("path", "")))
                    if not target.is_file():
                        return {
                            "jsonrpc": "2.0",
                            "id": req_id,
                            "error": {"code": -32602, "message": "File not found"},
                        }
                    return {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {"content": [{"type": "text", "text": target.read_text(encoding="utf-8")}]},
                    }
                return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"Unknown tool: {name}"}}

            if method == "resources/read":
                uri = str(params.get("uri", ""))
                if not uri.startswith("workspace://"):
                    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": "Unsupported URI scheme"}}
                rel = uri.removeprefix("workspace://")
                target = self._safe_resolve(rel)
                if not target.is_file():
                    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": "Resource not found"}}
                mime = "application/json" if target.suffix == ".json" else "text/markdown"
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "contents": [
                            {"uri": uri, "mimeType": mime, "text": target.read_text(encoding="utf-8")}
                        ]
                    },
                }

            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}
        except PermissionError as exc:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": str(exc)}}


class MCPClient:
    """Thin client calling an MCPWorkspaceServer over JSON-RPC 2.0 lines."""

    def __init__(self, server: MCPWorkspaceServer) -> None:
        self.server = server
        self._seq = 0

    def call(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        self._seq += 1
        req: dict[str, Any] = {"jsonrpc": "2.0", "id": self._seq, "method": method}
        if params is not None:
            req["params"] = params
        return json.loads(self.server.handle_json_line(json.dumps(req, ensure_ascii=False)))


def run_expert() -> dict[str, Any]:
    """Run full MCP handshake, real workspace file reads, and path-traversal security test."""
    seed_everything(42)
    ws = load_mcp_workspace_root()
    client = MCPClient(MCPWorkspaceServer(ws))

    with measure_latency("mcp_session") as timer:
        init = client.call("initialize")
        tools = client.call("tools/list")
        count_res = client.call("tools/call", {"name": "counting_chars", "arguments": {"text": "MCP v1.0"}})
        read_policy = client.call("resources/read", {"uri": "workspace://policy_handbook.md"})
        read_metrics = client.call("tools/call", {"name": "read_workspace_file", "arguments": {"path": "metrics_q4.json"}})
        traversal = client.call("resources/read", {"uri": "workspace://../../etc/passwd"})
        abs_traversal = client.call("tools/call", {"name": "read_workspace_file", "arguments": {"path": "/etc/hosts"}})
        unknown_method = client.call("tools/explode")

    metrics_obj = json.loads(read_metrics["result"]["content"][0]["text"])
    result = {
        "protocol_version": init["result"]["protocolVersion"],
        "workspace_dir": str(ws.relative_to(_REPO_ROOT)),
        "tools_count": len(tools["result"]["tools"]),
        "counting_chars_result": json.loads(count_res["result"]["content"][0]["text"]),
        "resource_read_ok": "result" in read_policy and "500,000 KRW" in read_policy["result"]["contents"][0]["text"],
        "metrics_q4_quarter": metrics_obj["quarter"],
        "metrics_q4_calls": metrics_obj["mcp_tool_calls"],
        "traversal_blocked": "error" in traversal and traversal["error"]["code"] == -32602,
        "abs_traversal_blocked": "error" in abs_traversal and abs_traversal["error"]["code"] == -32602,
        "unknown_method_code": unknown_method["error"]["code"],
        "transcript": [
            {"step": "initialize", "ok": "result" in init},
            {"step": "tools/list", "count": len(tools["result"]["tools"])},
            {"step": "resources/read(policy_handbook.md)", "ok": "result" in read_policy},
            {"step": "tools/call(read_workspace_file:metrics_q4.json)", "ok": "result" in read_metrics},
            {"step": "resources/read(../../etc/passwd)", "blocked": "error" in traversal},
            {"step": "tools/call(read_workspace_file:/etc/hosts)", "blocked": "error" in abs_traversal},
            {"step": "tools/explode", "error_code": unknown_method["error"]["code"]},
        ],
        "elapsed_ms": timer["elapsed_ms"],
    }
    out_path = save_output_json("ch03_mcp_session.json", result)
    result["output_file"] = str(out_path.relative_to(_REPO_ROOT))
    return result


if __name__ == "__main__":
    print_report("ch03_expert", run_expert())
