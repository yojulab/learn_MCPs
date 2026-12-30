"""Expert demo: MCP JSON-RPC 2.0 Server/Client with resources/read & path-traversal guard."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import Any

from shared.env_config import measure_latency, print_report, seed_everything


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
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "contents": [
                            {"uri": uri, "mimeType": "text/plain", "text": target.read_text(encoding="utf-8")}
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
    """Run full MCP handshake, tool call, resource read, and path-traversal security test."""
    seed_everything(42)
    with tempfile.TemporaryDirectory() as tmpdir:
        ws = Path(tmpdir)
        (ws / "notes.txt").write_text("MCP 표준 프로토콜 실습 문서입니다.", encoding="utf-8")

        client = MCPClient(MCPWorkspaceServer(ws))
        with measure_latency("mcp_session") as timer:
            init = client.call("initialize")
            tools = client.call("tools/list")
            count_res = client.call("tools/call", {"name": "counting_chars", "arguments": {"text": "MCP v1.0"}})
            read_ok = client.call("resources/read", {"uri": "workspace://notes.txt"})
            traversal = client.call("resources/read", {"uri": "workspace://../../etc/passwd"})
            unknown_method = client.call("tools/explode")

    return {
        "protocol_version": init["result"]["protocolVersion"],
        "tools_count": len(tools["result"]["tools"]),
        "counting_chars_result": json.loads(count_res["result"]["content"][0]["text"]),
        "resource_read_ok": "result" in read_ok and "MCP" in read_ok["result"]["contents"][0]["text"],
        "traversal_blocked": "error" in traversal and traversal["error"]["code"] == -32602,
        "unknown_method_code": unknown_method["error"]["code"],
        "elapsed_ms": timer["elapsed_ms"],
    }


if __name__ == "__main__":
    print_report("ch03_expert", run_expert())
