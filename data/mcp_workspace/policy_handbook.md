# Enterprise MCP & Tool Policy Handbook

## 1. Refund & Idempotency Policy
- 단일 자동 환불 한도는 **500,000 KRW** 입니다.
- 모든 비멱등(non-idempotent) 변경 도구는 `idempotency_key` 를 필수로 요구합니다.
- 주문 번호는 정규식 `^ORD-\d{4}$` 형식을 통과해야 합니다.

## 2. MCP Workspace Sandbox Rules
- `resources/read` 및 `read_workspace_file` 도구는 `data/mcp_workspace/` 내부 파일만 허용합니다.
- `../`, 절대 경로, 심볼릭 링크를 통한 워크스페이스 이탈 시도는 JSON-RPC 오류 `-32602` 로 즉시 차단합니다.

## 3. Observability & Evaluation Rules
- 모든 에이전트 실행은 32자리 소문자 16진수 `trace_id` 를 루트부터 자식 span 까지 전파해야 합니다.
- Judge 평가는 `(A, B)` / `(B, A)` Position-Swap 교차 평가로 위치 편향을 상쇄해야 합니다.
