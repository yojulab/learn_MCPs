# learn_MCPs

> **Part 3-1. LLM 8일차: 도구 호출 · MCP · LLM 관측 및 평가**

정규식 인텐트 라우터와 BLEU/ROUGE의 한계에서 출발해, Pydantic 기반 Function/Tool Calling 루프, 표준 MCP JSON-RPC 2.0 서버/클라이언트(경로 탈출 보안 가드 포함), 그리고 A/B Position-Swap 편향 제거 LLM-as-a-Judge 및 Langfuse v4 / OpenTelemetry 호환 32-hex 트레이싱까지 오프라인으로 학습하는 저장소입니다.

## 아키텍처 개요

```mermaid
flowchart LR
    A["ch01: Regex Router & BLEU/ROUGE (고전 평가 한계)"] --> B["ch02: Function / Tool Calling (스키마 자동 추출)"]
    B --> C["ch03: MCP JSON-RPC 2.0 (보안 가드 서버/클라이언트)"]
    C --> D["ch04: LLM-as-a-Judge & Tracing (Langfuse v4 호환)"]
```

## Docker 3단계 빠른 시작

```bash
cd dockers
chmod +x run.sh
./run.sh --profile app up -d --build
./run.sh exec app pytest -v
```

로컬 가상환경에서는 아래 명령으로 실행합니다.

```bash
PYTHONPATH=. /tmp/lecture_venv/bin/pytest chapters -v
```

## 실습 파일 구성 가이드

| 파일 | 역할 | 권장 학습 방식 |
| :--- | :--- | :--- |
| `01_beginner.py` | 핵심 개념 최소 동작 코드 | 라우팅, 스키마, JSON-RPC, 평가 원리 파악 |
| `02_expert.py` | 검증·재시도·보안 가드·정량 보정 코드 | 실무형 Tool Loop 및 트레이싱 구조 학습 |
| `lab_minimal.ipynb` | Beginner vs Expert 비교 실행 노트북 | 지표 비교 및 요청/응답 트레이스 확인 |
| `test_chXX.py` | pytest 정량 불변식 자동 검증 | 보안·편향 제거·트레이스 ID 규격 확인 |

## 챕터 목록 (`chapters/`)

| 챕터 | 주제 | 핵심 기술 |
| :--- | :--- | :--- |
| `ch01_classic_regex_router_bleu_rouge` | Regex 라우터 & BLEU/ROUGE/PPL | 복합 질의 실패, Brevity Penalty, LCS, 패러프레이즈 사각지대 |
| `ch02_modern_function_tool_calling` | Pydantic Function/Tool Calling | JSON Schema 자동 추출, 멱등성 키, 구조화 에러 재시도 |
| `ch03_modern_mcp_jsonrpc_server_client` | MCP JSON-RPC 2.0 서버/클라이언트 | `initialize`/`tools/list`/`tools/call`/`resources/read`, 경로 탈출 차단 |
| `ch04_modern_llm_judge_langfuse_tracing` | LLM-as-a-Judge & Langfuse v4 트레이싱 | A/B Position-Swap, Cohen's Kappa, 32-hex `trace_id` 전파 |

---

## Legacy / Reference Archive

## from [MCP server example](https://github.com/modelcontextprotocol/servers)

# Model Context Protocol servers
Each MCP server is implemented with either the [Typescript MCP SDK](https://github.com/modelcontextprotocol/typescript-sdk) or [Python MCP SDK](https://github.com/modelcontextprotocol/python-sdk).
