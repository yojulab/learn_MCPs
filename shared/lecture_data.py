"""Deterministic offline lecture datasets for learn_MCPs.

Generates and loads:
- data/eval/chatbot_eval_pairs.jsonl (20 rows: compound queries, paraphrases, human prefs)
- data/mcp_workspace/policy_handbook.md (sandbox markdown served by MCP server)
- data/mcp_workspace/metrics_q4.json (sandbox JSON metrics served by MCP server)
- data/README.md
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "data"
EVAL_DIR = DATA_DIR / "eval"
MCP_WORKSPACE_DIR = DATA_DIR / "mcp_workspace"
OUTPUTS_DIR = DATA_DIR / "outputs"

EVAL_PAIRS_PATH = EVAL_DIR / "chatbot_eval_pairs.jsonl"
POLICY_HANDBOOK_PATH = MCP_WORKSPACE_DIR / "policy_handbook.md"
METRICS_Q4_PATH = MCP_WORKSPACE_DIR / "metrics_q4.json"
DATA_README_PATH = DATA_DIR / "README.md"


def _build_eval_pairs() -> list[dict[str, Any]]:
    return [
        {
            "id": "pair-01",
            "query": "오늘 서울 날씨 알려줘",
            "expected_intents": ["weather"],
            "is_compound": False,
            "reference": "서울은 오늘 오전부터 맑고 낮 기온이 따뜻할 예정입니다",
            "paraphrase": "금일 수도 하늘이 화창하며 한낮에는 포근한 기온을 보입니다",
            "short_candidate": "서울은 맑고",
            "response_a": "서울은 맑음, 근거 수치 검증 후 외출 단계 실행 권장.",
            "response_b": "맑습니다.",
            "human_label": "A",
            "token_probs_confident": [0.85, 0.90, 0.88, 0.92],
            "token_probs_uncertain": [0.15, 0.22, 0.18, 0.25],
        },
        {
            "id": "pair-02",
            "query": "내일 회의 일정 조회해줘",
            "expected_intents": ["calendar"],
            "is_compound": False,
            "reference": "내일 오전 10시에 주간 아키텍처 점검 회의가 예정되어 있습니다",
            "paraphrase": "명일 10시경 시스템 설계 리뷰 미팅이 잡혀 있어요",
            "short_candidate": "내일 10시",
            "response_a": "짧음",
            "response_b": "10시 회의 근거와 예시 검증을 거쳐 준비 단계 적용 권장.",
            "human_label": "B",
            "token_probs_confident": [0.84, 0.89, 0.86, 0.91],
            "token_probs_uncertain": [0.18, 0.21, 0.24, 0.19],
        },
        {
            "id": "pair-03",
            "query": "서울 날씨 알려주고 내일 일정도 확인해줘",
            "expected_intents": ["weather", "calendar"],
            "is_compound": True,
            "reference": "서울은 맑고 내일 오전 10시 회의 일정이 있습니다",
            "paraphrase": "수도 기상은 쾌청하며 명일 오전에 미팅이 배정되었습니다",
            "short_candidate": "서울 맑음",
            "response_a": "근거 예시 적용",
            "response_b": "근거 예시 적용",
            "human_label": "tie",
            "token_probs_confident": [0.86, 0.88, 0.90, 0.87],
            "token_probs_uncertain": [0.20, 0.17, 0.23, 0.26],
        },
        {
            "id": "pair-04",
            "query": "달러 환율 확인 후 오늘 회의 일정 변경해줘",
            "expected_intents": ["fx", "calendar"],
            "is_compound": True,
            "reference": "원달러 환율은 1350원이며 오늘 회의는 오후 3시로 변경되었습니다",
            "paraphrase": "USD 매매기준율은 천삼백오십원이고 금일 미팅은 15시로 이동했어요",
            "short_candidate": "환율 1350원",
            "response_a": "환율 수치 검증 완료, 일정 변경 다음 단계 실행.",
            "response_b": "검토 필요.",
            "human_label": "A",
            "token_probs_confident": [0.83, 0.91, 0.89, 0.84],
            "token_probs_uncertain": [0.16, 0.25, 0.19, 0.22],
        },
        {
            "id": "pair-05",
            "query": "부산 기온과 주간 캘린더를 동시에 보여줘",
            "expected_intents": ["weather", "calendar"],
            "is_compound": True,
            "reference": "부산 기온은 21도이고 이번 주 회의는 총 4건입니다",
            "paraphrase": "해운대 일대 온도는 21도이며 금주 미팅은 네 개 등록되어 있습니다",
            "short_candidate": "부산 21도",
            "response_a": "추가 확인",
            "response_b": "수치 근거 검증 후 주간 일정 단계별 적용 권장.",
            "human_label": "B",
            "token_probs_confident": [0.87, 0.85, 0.92, 0.88],
            "token_probs_uncertain": [0.21, 0.19, 0.16, 0.24],
        },
        {
            "id": "pair-06",
            "query": "현재 달러 환율이 얼마야?",
            "expected_intents": ["fx"],
            "is_compound": False,
            "reference": "현재 달러 환율은 1352원 기준입니다",
            "paraphrase": "지금 USD 시세는 1352원 선에서 움직이고 있습니다",
            "short_candidate": "1352원",
            "response_a": "예시와 근거 수치 검증 후 환전 단계 실행 권장.",
            "response_b": "괜찮습니다.",
            "human_label": "A",
            "token_probs_confident": [0.90, 0.88, 0.86, 0.89],
            "token_probs_uncertain": [0.14, 0.20, 0.22, 0.18],
        },
        {
            "id": "pair-07",
            "query": "환불 정책 문서 요약하고 주문 ORD-1024 상태 확인해줘",
            "expected_intents": ["policy", "order"],
            "is_compound": True,
            "reference": "7일 이내 미사용 상품은 전액 환불되며 ORD-1024는 배송 완료입니다",
            "paraphrase": "일주일 내 개봉 전 제품은 100% 반환 가능하고 해당 주문은 도착했습니다",
            "short_candidate": "7일 내 환불",
            "response_a": "주문 확인",
            "response_b": "정책 근거와 예시 검증을 거쳐 환불 단계 적용 권장.",
            "human_label": "B",
            "token_probs_confident": [0.82, 0.87, 0.89, 0.90],
            "token_probs_uncertain": [0.19, 0.23, 0.17, 0.21],
        },
        {
            "id": "pair-08",
            "query": "4분기 매출 지표 알려줘",
            "expected_intents": ["metrics"],
            "is_compound": False,
            "reference": "4분기 매출은 124억 원이며 전년 대비 18퍼센트 성장했습니다",
            "paraphrase": "Q4 실적은 124억 규모로 작년보다 18% 상승한 수치입니다",
            "short_candidate": "124억 원",
            "response_a": "수치 근거 검증 후 분기 리포트 단계별 실행 권장.",
            "response_b": "좋아요.",
            "human_label": "A",
            "token_probs_confident": [0.89, 0.91, 0.85, 0.87],
            "token_probs_uncertain": [0.15, 0.18, 0.24, 0.20],
        },
        {
            "id": "pair-09",
            "query": "제주 날씨 확인하고 출장 환율 예산 계산해줘",
            "expected_intents": ["weather", "fx"],
            "is_compound": True,
            "reference": "제주는 구름이 많고 출장 환율 기준 예산은 135만원입니다",
            "paraphrase": "제주도는 흐린 편이며 여행 외화 비용은 백삼십오만원으로 추산됩니다",
            "short_candidate": "제주 흐림",
            "response_a": "근거 수치 검증",
            "response_b": "근거 수치 검증",
            "human_label": "tie",
            "token_probs_confident": [0.85, 0.84, 0.88, 0.90],
            "token_probs_uncertain": [0.22, 0.17, 0.21, 0.25],
        },
        {
            "id": "pair-10",
            "query": "보안 규정상 경로 탈출 차단이 왜 필요해?",
            "expected_intents": ["policy", "security"],
            "is_compound": True,
            "reference": "워크스페이스 외부 파일 열람을 막기 위해 경로 정규화와 탈출 검사가 필수입니다",
            "paraphrase": "샌드박스 바깥 시스템 리소스 접근을 차단하려면 path resolve 검증이 요구됩니다",
            "short_candidate": "외부 접근 차단",
            "response_a": "보안 근거와 예시 검증 후 가드 단계 적용 권장.",
            "response_b": "필요해요.",
            "human_label": "A",
            "token_probs_confident": [0.88, 0.92, 0.86, 0.85],
            "token_probs_uncertain": [0.16, 0.20, 0.19, 0.23],
        },
        {
            "id": "pair-11",
            "query": "내일 일정에 팀 회고 미팅을 추가하고 날씨 알림도 설정해줘",
            "expected_intents": ["calendar", "weather"],
            "is_compound": True,
            "reference": "내일 오후 4시에 팀 회고 미팅을 등록하고 날씨 알림을 활성화했습니다",
            "paraphrase": "명일 16시 회고 스케줄 생성과 기상 통보 옵션을 켰습니다",
            "short_candidate": "회고 등록",
            "response_a": "완료",
            "response_b": "일정 근거와 수치 검증 후 알림 단계 실행 권장.",
            "human_label": "B",
            "token_probs_confident": [0.83, 0.86, 0.90, 0.88],
            "token_probs_uncertain": [0.20, 0.22, 0.18, 0.15],
        },
        {
            "id": "pair-12",
            "query": "MCP initialize 핸드셰이크의 역할을 설명해줘",
            "expected_intents": ["mcp"],
            "is_compound": False,
            "reference": "initialize 요청은 프로토콜 버전과 서버 기능을 협상하는 초기 단계입니다",
            "paraphrase": "클라이언트와 서버가 지원 스펙과 버전을 맞추는 연결 절차입니다",
            "short_candidate": "버전 협상",
            "response_a": "스펙 근거와 예시 검증 후 연결 단계 실행 권장.",
            "response_b": "연결입니다.",
            "human_label": "A",
            "token_probs_confident": [0.91, 0.87, 0.89, 0.86],
            "token_probs_uncertain": [0.17, 0.24, 0.19, 0.22],
        },
        {
            "id": "pair-13",
            "query": "도구 호출 시 멱등성 키가 중요한 이유는?",
            "expected_intents": ["tools"],
            "is_compound": False,
            "reference": "네트워크 재시도 상황에서도 환불이나 결제 중복 실행을 방지하기 위함입니다",
            "paraphrase": "동일 요청이 다시 도착할 때 이중 과금을 막아 주는 안전장치입니다",
            "short_candidate": "중복 방지",
            "response_a": "중요함",
            "response_b": "예시와 근거 수치 검증 후 멱등성 단계 적용 권장.",
            "human_label": "B",
            "token_probs_confident": [0.86, 0.90, 0.84, 0.91],
            "token_probs_uncertain": [0.18, 0.16, 0.25, 0.21],
        },
        {
            "id": "pair-14",
            "query": "4분기 지연시간 지표 확인하고 슬랙 캘린더에 보고 일정 잡아줘",
            "expected_intents": ["metrics", "calendar"],
            "is_compound": True,
            "reference": "4분기 p95 지연시간은 142ms이며 금요일 오전 보고 일정을 등록했습니다",
            "paraphrase": "Q4 응답속도 95퍼센타일은 142밀리초이고 주간 리뷰를 스케줄링했어요",
            "short_candidate": "p95 142ms",
            "response_a": "지표 근거 예시 적용",
            "response_b": "지표 근거 예시 적용",
            "human_label": "tie",
            "token_probs_confident": [0.88, 0.85, 0.87, 0.92],
            "token_probs_uncertain": [0.23, 0.19, 0.20, 0.17],
        },
        {
            "id": "pair-15",
            "query": "JSON-RPC 에러 코드 -32601 의미가 뭐야?",
            "expected_intents": ["mcp"],
            "is_compound": False,
            "reference": "-32601은 요청한 메서드가 서버에 존재하지 않음을 뜻합니다",
            "paraphrase": "해당 코드는 미지원 RPC 메서드를 호출했을 때 반환되는 표준 오류입니다",
            "short_candidate": "Method not found",
            "response_a": "규격 근거와 예시 검증 후 핸들러 단계 실행 권장.",
            "response_b": "에러 코드입니다.",
            "human_label": "A",
            "token_probs_confident": [0.89, 0.88, 0.91, 0.84],
            "token_probs_uncertain": [0.15, 0.21, 0.23, 0.18],
        },
        {
            "id": "pair-16",
            "query": "오늘 서울 기온이랑 달러 환율 둘 다 알려줘",
            "expected_intents": ["weather", "fx"],
            "is_compound": True,
            "reference": "서울 기온은 19도이며 달러 환율은 1350원입니다",
            "paraphrase": "수도 온도는 십구도이고 USD 기준가는 1350원으로 집계됩니다",
            "short_candidate": "19도 1350원",
            "response_a": "확인 완료",
            "response_b": "수치 근거 검증 후 조회 결과 단계별 적용 권장.",
            "human_label": "B",
            "token_probs_confident": [0.85, 0.89, 0.87, 0.86],
            "token_probs_uncertain": [0.19, 0.20, 0.22, 0.16],
        },
        {
            "id": "pair-17",
            "query": "LLM 평가에서 Position-Swap을 쓰는 이유는?",
            "expected_intents": ["eval"],
            "is_compound": False,
            "reference": "앞쪽 슬롯에 배치된 응답을 과대평가하는 위치 편향을 상쇄하기 위해서입니다",
            "paraphrase": "A와 B 순서를 뒤바꿔 교차 평가하면 순서 선호 오류를 제거할 수 있습니다",
            "short_candidate": "위치 편향 제거",
            "response_a": "편향 근거와 수치 검증 후 교차 평가 단계 실행 권장.",
            "response_b": "좋습니다.",
            "human_label": "A",
            "token_probs_confident": [0.90, 0.86, 0.88, 0.91],
            "token_probs_uncertain": [0.14, 0.22, 0.17, 0.24],
        },
        {
            "id": "pair-18",
            "query": "Cohen's Kappa가 0.8 이상이면 어떤 의미야?",
            "expected_intents": ["eval"],
            "is_compound": False,
            "reference": "평가자와 사람 라벨 간 일치도가 거의 완벽한 수준임을 의미합니다",
            "paraphrase": "우연 일치를 보정한 신뢰도 지표가 매우 높다고 해석합니다",
            "short_candidate": "높은 일치도",
            "response_a": "높음",
            "response_b": "통계 근거와 예시 검증 후 운영 적용 단계 권장.",
            "human_label": "B",
            "token_probs_confident": [0.87, 0.92, 0.85, 0.89],
            "token_probs_uncertain": [0.21, 0.18, 0.24, 0.19],
        },
        {
            "id": "pair-19",
            "query": "정책 문서 읽고 환불 한도와 트레이스 ID 규격 알려줘",
            "expected_intents": ["policy", "eval"],
            "is_compound": True,
            "reference": "환불 한도는 50만원이며 trace_id는 32자리 소문자 16진수 규격입니다",
            "paraphrase": "최대 반환액은 500,000원이고 추적 식별자는 32-hex 형식을 따릅니다",
            "short_candidate": "50만원 32-hex",
            "response_a": "한도 근거와 수치 검증 후 규격 단계 실행 권장.",
            "response_b": "규격 참고.",
            "human_label": "A",
            "token_probs_confident": [0.86, 0.88, 0.90, 0.85],
            "token_probs_uncertain": [0.16, 0.23, 0.20, 0.17],
        },
        {
            "id": "pair-20",
            "query": "Langfuse v4 호환 span 기록 시 주의할 점은?",
            "expected_intents": ["eval"],
            "is_compound": False,
            "reference": "모든 자식 span이 동일한 32-hex trace_id와 parent_span_id를 공유해야 합니다",
            "paraphrase": "하위 관측 구간이 하나의 루트 추적 ID로 일관되게 연결되도록 전파해야 합니다",
            "short_candidate": "trace_id 전파",
            "response_a": "근거와 예시 검증 후 단계 적용 권장.",
            "response_b": "근거와 예시 검증 후 단계 적용 권장.",
            "human_label": "tie",
            "token_probs_confident": [0.89, 0.87, 0.91, 0.88],
            "token_probs_uncertain": [0.18, 0.21, 0.19, 0.22],
        },
    ]


def _build_policy_handbook() -> str:
    return """# Enterprise MCP & Tool Policy Handbook

## 1. Refund & Idempotency Policy
- 단일 자동 환불 한도는 **500,000 KRW** 입니다.
- 모든 비멱등(non-idempotent) 변경 도구는 `idempotency_key` 를 필수로 요구합니다.
- 주문 번호는 정규식 `^ORD-\\d{4}$` 형식을 통과해야 합니다.

## 2. MCP Workspace Sandbox Rules
- `resources/read` 및 `read_workspace_file` 도구는 `data/mcp_workspace/` 내부 파일만 허용합니다.
- `../`, 절대 경로, 심볼릭 링크를 통한 워크스페이스 이탈 시도는 JSON-RPC 오류 `-32602` 로 즉시 차단합니다.

## 3. Observability & Evaluation Rules
- 모든 에이전트 실행은 32자리 소문자 16진수 `trace_id` 를 루트부터 자식 span 까지 전파해야 합니다.
- Judge 평가는 `(A, B)` / `(B, A)` Position-Swap 교차 평가로 위치 편향을 상쇄해야 합니다.
"""


def _build_metrics_q4() -> dict[str, Any]:
    return {
        "quarter": "2026-Q4",
        "revenue_krw_billion": 124.5,
        "yoy_growth_pct": 18.2,
        "mcp_tool_calls": 48210,
        "p95_latency_ms": 142.0,
        "idempotency_dedup_hits": 612,
        "traversal_blocks": 37,
        "judge_cohens_kappa": 0.86,
    }


def _build_data_readme() -> str:
    return """# `data/` — `learn_MCPs` 오프라인 실습 데이터셋

모든 파일은 `python3 -m shared.lecture_data` 로 결정론적으로 생성/검증됩니다 (`seed=42`, 네트워크 불필요).

| 경로 | 용도 | Git 추적 |
| :--- | :--- | :--- |
| `eval/chatbot_eval_pairs.jsonl` | 20건 복합 질의 · 패러프레이즈 · 사람 선호 라벨 평가셋 (ch01/ch04) | 추적 |
| `mcp_workspace/policy_handbook.md` | MCP 샌드박스 `resources/read` · `tools/call` 대상 정책 문서 (ch03) | 추적 |
| `mcp_workspace/metrics_q4.json` | MCP 샌드박스 Q4 운영 지표 JSON (ch03) | 추적 |
| `outputs/` | 챕터 실행 산출물 (`*.json`, `*.jsonl`) | `.gitignore` |
"""


def ensure_all_datasets(force: bool = False) -> dict[str, str]:
    """Create deterministic disk datasets under data/ if missing (or when force=True)."""
    EVAL_DIR.mkdir(parents=True, exist_ok=True)
    MCP_WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    if force or not EVAL_PAIRS_PATH.exists():
        rows = _build_eval_pairs()
        EVAL_PAIRS_PATH.write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
            encoding="utf-8",
        )
    if force or not POLICY_HANDBOOK_PATH.exists():
        POLICY_HANDBOOK_PATH.write_text(_build_policy_handbook(), encoding="utf-8")
    if force or not METRICS_Q4_PATH.exists():
        METRICS_Q4_PATH.write_text(
            json.dumps(_build_metrics_q4(), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    if force or not DATA_README_PATH.exists():
        DATA_README_PATH.write_text(_build_data_readme(), encoding="utf-8")

    return {
        "eval_pairs": str(EVAL_PAIRS_PATH),
        "policy_handbook": str(POLICY_HANDBOOK_PATH),
        "metrics_q4": str(METRICS_Q4_PATH),
        "data_readme": str(DATA_README_PATH),
    }


def load_eval_pairs() -> list[dict[str, Any]]:
    ensure_all_datasets()
    lines = [ln.strip() for ln in EVAL_PAIRS_PATH.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return [json.loads(ln) for ln in lines]


def load_mcp_workspace_root() -> Path:
    ensure_all_datasets()
    return MCP_WORKSPACE_DIR


def save_output_json(filename: str, payload: dict[str, Any]) -> Path:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    out = OUTPUTS_DIR / filename
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


def save_output_jsonl(filename: str, rows: list[dict[str, Any]]) -> Path:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    out = OUTPUTS_DIR / filename
    out.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
        encoding="utf-8",
    )
    return out


if __name__ == "__main__":
    paths = ensure_all_datasets(force=True)
    print(json.dumps({"repo": "learn_MCPs", "generated": paths}, ensure_ascii=False, indent=2))
