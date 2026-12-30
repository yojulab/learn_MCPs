# `data/` — `learn_MCPs` 오프라인 실습 데이터셋

모든 파일은 `python3 -m shared.lecture_data` 로 결정론적으로 생성/검증됩니다 (`seed=42`, 네트워크 불필요).

| 경로 | 용도 | Git 추적 |
| :--- | :--- | :--- |
| `eval/chatbot_eval_pairs.jsonl` | 20건 복합 질의 · 패러프레이즈 · 사람 선호 라벨 평가셋 (ch01/ch04) | 추적 |
| `mcp_workspace/policy_handbook.md` | MCP 샌드박스 `resources/read` · `tools/call` 대상 정책 문서 (ch03) | 추적 |
| `mcp_workspace/metrics_q4.json` | MCP 샌드박스 Q4 운영 지표 JSON (ch03) | 추적 |
| `outputs/` | 챕터 실행 산출물 (`*.json`, `*.jsonl`) | `.gitignore` |
