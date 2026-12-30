# ch02_modern_function_tool_calling

## 1. 단원 학습 목표 & 아키텍처 위치

- Pydantic 모델에서 JSON Schema를 자동 추출해 LLM에 제공하는 **Tool Registry**를 구축합니다.
- 인자 검증(Validation), **멱등성 키(Idempotency Key)** 중복 실행 방지, 그리고 오류 피드백 재시도를 포함한 **Function Calling Loop**를 완성합니다.

## 2. 아키텍처 / 파이프라인 다이어그램 (Mermaid)

```mermaid
flowchart LR
    A["Pydantic Args Schema"] --> B["Tool Registry (JSON Schema 자동 추출)"]
    B --> C["LLM Tool Call Request"]
    C --> D["Arg Validation + Idempotency Cache"]
    D -->|검증 실패| E["Structured Tool Error Feedback Retry"]
    E --> C
    D -->|성공| F["Tool Result Execution"]
```

## 3. 디렉터리 및 소스 파일 구조

| 파일 | 설명 |
| :--- | :--- |
| `01_beginner.py` | Pydantic `model_json_schema()` 기반 최소 Tool Registry 예제 |
| `02_expert.py` | 멱등성 키 캐시 + 인자 검증 + 구조화 에러 피드백 재시도 루프 |
| `lab_minimal.ipynb` | Beginner vs Expert 비교 실행 노트북 |
| `test_ch02.py` | 스키마 추출, 중복 실행 방지(Idempotency), 재시도 복구 불변식 테스트 |

## 4. 실습 방식 & 실행 명령어

### Docker 실행
```bash
cd dockers && ./run.sh exec app python chapters/ch02_modern_function_tool_calling/01_beginner.py
cd dockers && ./run.sh exec app python chapters/ch02_modern_function_tool_calling/02_expert.py
cd dockers && ./run.sh exec app pytest chapters/ch02_modern_function_tool_calling -v
```

### 로컬 실행
```bash
PYTHONPATH=. /tmp/lecture_venv/bin/python chapters/ch02_modern_function_tool_calling/01_beginner.py
PYTHONPATH=. /tmp/lecture_venv/bin/python chapters/ch02_modern_function_tool_calling/02_expert.py
PYTHONPATH=. /tmp/lecture_venv/bin/pytest chapters/ch02_modern_function_tool_calling -v
```

### AI CLI 실습 프롬프트 예시
1. `"ch02 02_expert.py에 환율 조회 도구(get_fx_rate)를 추가하고 JSON Schema가 자동 등록되는지 확인해줘."`
2. `"동일 idempotency_key로 결제/환불 도구를 2번 호출할 때 실제 실행 횟수가 1회인지 검증해줘."`
3. `"도구 에러를 예외로 던지지 않고 구조화 JSON으로 모델에 돌려주는 이유를 설명해줘."`

## 5. 핵심 체크리스트 & 실무 팁

- [ ] 부작용(Side-effect)이 있는 도구(결제, 티켓 생성, 발송)는 **멱등성 키**를 필수로 적용했는가?
- [ ] Pydantic 검증 오류 시 전체 스택트레이스 대신 **필드별 구조화 에러**를 모델에 반환하는가?
- [ ] 등록되지 않은 도구 이름 호출(`unknown_tool`)을 안전하게 거부하는가?
