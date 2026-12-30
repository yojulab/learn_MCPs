# ch03_modern_mcp_jsonrpc_server_client

## 1. 단원 학습 목표 & 아키텍처 위치

- MCP(Model Context Protocol) 표준 **JSON-RPC 2.0** 메서드(`initialize`, `tools/list`, `tools/call`, `resources/read`)를 지원하는 인메모리/stdio 파이썬 서버·클라이언트를 구현합니다.
- `Path.resolve().is_relative_to(workspace_root)` 기반 **경로 탈출(Path Traversal, `../../etc/passwd`) 보안 가드**를 검증합니다.

## 2. 아키텍처 / 파이프라인 다이어그램 (Mermaid)

```mermaid
flowchart LR
    A["MCP Client (JSON-RPC 2.0)"] --> B["initialize / tools/list"]
    A --> C["tools/call / resources/read"]
    C --> D["Path-Traversal Guard (is_relative_to)"]
    D -->|허용| E["Workspace Tool / Resource 실행"]
    D -->|차단| F["JSON-RPC Error (-32602)"]
```

## 3. 디렉터리 및 소스 파일 구조

| 파일 | 설명 |
| :--- | :--- |
| `01_beginner.py` | JSON-RPC 2.0 `initialize` / `tools/list` / `tools/call` 최소 서버·클라이언트 |
| `02_expert.py` | `resources/read`, 임시 워크스페이스 파일 읽기, 경로 탈출(`../`) 보안 차단 및 에러 코드 검증 |
| `lab_minimal.ipynb` | Beginner vs Expert 비교 실행 노트북 |
| `test_ch03.py` | 표준 JSON-RPC 2.0 프로토콜 계약, 정상 리소스 읽기, 경로 탈출 차단 테스트 |

## 4. 실습 방식 & 실행 명령어

### Docker 실행
```bash
cd dockers && ./run.sh exec app python chapters/ch03_modern_mcp_jsonrpc_server_client/01_beginner.py
cd dockers && ./run.sh exec app python chapters/ch03_modern_mcp_jsonrpc_server_client/02_expert.py
cd dockers && ./run.sh exec app pytest chapters/ch03_modern_mcp_jsonrpc_server_client -v
```

### 로컬 실행
```bash
PYTHONPATH=. /tmp/lecture_venv/bin/python chapters/ch03_modern_mcp_jsonrpc_server_client/01_beginner.py
PYTHONPATH=. /tmp/lecture_venv/bin/python chapters/ch03_modern_mcp_jsonrpc_server_client/02_expert.py
PYTHONPATH=. /tmp/lecture_venv/bin/pytest chapters/ch03_modern_mcp_jsonrpc_server_client -v
```

### AI CLI 실습 프롬프트 예시
1. `"ch03 02_expert.py의 counting_chars 도구를 기존 src/counting-chars TypeScript MCP 서버와 비교해줘."`
2. `"심볼릭 링크나 '../secret.txt' 요청이 들어왔을 때 JSON-RPC 에러 코드 -32602가 반환되는지 확인해줘."`
3. `"tools/list 응답에 inputSchema 필드를 확장해 새로운 search_notes 도구를 등록해줘."`

## 5. 핵심 체크리스트 & 실무 팁

- [ ] 모든 JSON-RPC 응답에 `"jsonrpc": "2.0"`과 요청과 동일한 `id`가 포함되는가?
- [ ] 문자열 `startswith()`가 아니라 **`Path.resolve().is_relative_to()`** 로 경로 탈출을 차단했는가?
- [ ] 알 수 없는 메서드는 JSON-RPC 표준 에러 코드 **`-32601` (Method not found)** 을 반환하는가?
