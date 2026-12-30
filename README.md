# learn_MCPs

> **Part 3-1. LLM 8일차: 도구 호출 · MCP · LLM 관측 및 평가**

정규식 인텐트 라우터와 BLEU/ROUGE의 한계에서 출발해, Pydantic 기반 Function/Tool Calling 루프, 실제 샌드박스 파일(`data/mcp_workspace/`)을 서빙하는 표준 MCP JSON-RPC 2.0 서버/클라이언트(경로 탈출 보안 가드 포함), 그리고 A/B Position-Swap 편향 제거 LLM-as-a-Judge 및 Langfuse v4 / OpenTelemetry 호환 32-hex 트레이싱까지 **100% 오프라인**으로 학습하는 저장소입니다.

## 아키텍처 개요

```mermaid
flowchart LR
    D["data/: eval pairs & mcp_workspace"] --> A["ch01: Regex Router & BLEU/ROUGE (고전 평가 한계)"]
    A --> B["ch02: Function / Tool Calling (스키마 자동 추출·재시도)"]
    B --> C["ch03: MCP JSON-RPC 2.0 (실제 샌드박스 파일 서빙)"]
    C --> E["ch04: LLM-as-a-Judge & Tracing (Langfuse v4 호환)"]
```

## 데이터셋 생성 및 빠른 실행

```bash
# 1) 결정론적 오프라인 데이터셋 생성 (seed=42)
/tmp/lecture_venv/bin/python -m shared.lecture_data

# 2) PYTHONPATH 없이 챕터 스크립트 직접 실행 (결과는 data/outputs/ 저장)
env -u PYTHONPATH /tmp/lecture_venv/bin/python chapters/ch01_classic_regex_router_bleu_rouge/02_expert.py

# 3) 전체 자동 검증
/tmp/lecture_venv/bin/pytest chapters -v
```

## Docker 3단계 빠른 시작

```bash
cd dockers
chmod +x run.sh
./run.sh --profile app up -d --build
./run.sh exec app pytest -v
```

## 데이터셋 구조 (`data/`)

| 경로 | 설명 | Git 추적 |
| :--- | :--- | :--- |
| `data/eval/chatbot_eval_pairs.jsonl` | 복합 질의 · 패러프레이즈 · 사람 선호 라벨 20건 | 추적 |
| `data/mcp_workspace/policy_handbook.md` | MCP `resources/read` 대상 정책 핸드북 | 추적 |
| `data/mcp_workspace/metrics_q4.json` | MCP `tools/call` 대상 4분기 지표 JSON | 추적 |
| `data/outputs/` | 챕터 실행 산출물 (`ch01_classic_eval.json` ~ `ch04_traces.jsonl`) | `.gitignore` |

## 실습 파일 구성 가이드

| 파일 | 역할 | 권장 학습 방식 |
| :--- | :--- | :--- |
| `01_beginner.py` | 핵심 개념 최소 동작 코드 | `sys.path` 부트스트랩 포함, 직접 실행 가능 |
| `02_expert.py` | 검증·재시도·보안 가드·정량 보정 코드 | 실무형 Tool Loop 및 `data/outputs/` 저장 |
| `lab_minimal.ipynb` | Beginner vs Expert 비교 실행 노트북 | 지표 비교 및 요청/응답 트레이스 확인 |
| `test_chXX.py` | pytest 정량 불변식 자동 검증 | 보안·편향 제거·트레이스 ID·산출물 규격 확인 |

## 챕터 목록 (`chapters/`)

| 챕터 | 주제 | 핵심 기술 | 산출물 |
| :--- | :--- | :--- | :--- |
| `ch01_classic_regex_router_bleu_rouge` | Regex 라우터 & BLEU/ROUGE/PPL | 20건 복합 질의 실패, Brevity Penalty, LCS, 패러프레이즈 사각지대 | `data/outputs/ch01_classic_eval.json` |
| `ch02_modern_function_tool_calling` | Pydantic Function/Tool Calling | JSON Schema 자동 추출, 멱등성 키, 구조화 에러 재시도 | `data/outputs/ch02_tool_calling.json` |
| `ch03_modern_mcp_jsonrpc_server_client` | MCP JSON-RPC 2.0 서버/클라이언트 | `data/mcp_workspace/` 실파일 서빙, 상대/절대 경로 탈출 차단 | `data/outputs/ch03_mcp_session.json` |
| `ch04_modern_llm_judge_langfuse_tracing` | LLM-as-a-Judge & Langfuse v4 트레이싱 | 20건 A/B Position-Swap, Cohen's Kappa, 32-hex `trace_id` 전파 | `data/outputs/ch04_traces.jsonl` |

---

## Legacy / Reference Archive

## from [MCP server example](https://github.com/modelcontextprotocol/servers)

# Model Context Protocol servers
Each MCP server is implemented with either the [Typescript MCP SDK](https://github.com/modelcontextprotocol/typescript-sdk) or [Python MCP SDK](https://github.com/modelcontextprotocol/python-sdk).
