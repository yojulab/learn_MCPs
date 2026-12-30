# Ch03 — Modern MCP JSON-RPC 2.0 Server / Client

실제 샌드박스 워크스페이스(`data/mcp_workspace/policy_handbook.md`, `metrics_q4.json`)를 `resources/read` 및 `tools/call` 로 서빙하고, 상대(`../../etc/passwd`) 및 절대(`/etc/hosts`) 경로 탈출을 `-32602` 오류로 차단합니다.

## 실행
```bash
env -u PYTHONPATH /tmp/lecture_venv/bin/python chapters/ch03_modern_mcp_jsonrpc_server_client/01_beginner.py
env -u PYTHONPATH /tmp/lecture_venv/bin/python chapters/ch03_modern_mcp_jsonrpc_server_client/02_expert.py
```

## 산출물
- `data/outputs/ch03_mcp_session.json`
