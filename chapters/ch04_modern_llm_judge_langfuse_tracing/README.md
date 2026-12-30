# ch04_modern_llm_judge_langfuse_tracing

## 1. 단원 학습 목표 & 아키텍처 위치

- 다중 루브릭 **LLM-as-a-Judge** 평가기에서 발생하는 위치 편향(Position Bias)을 **A/B Position-Swap Debiasing**으로 제거합니다.
- 사람 라벨과의 일치도를 **Cohen's Kappa(κ)** 로 정량 보정합니다.
- Langfuse v4 / OpenTelemetry 규격과 호환되는 **결정론적 32-hex `trace_id` & 16-hex `span_id` 컨텍스트 전파 트레이서**를 구현합니다.

## 2. 아키텍처 / 파이프라인 다이어그램 (Mermaid)

```mermaid
flowchart LR
    A["Candidate A / B"] --> B["Multi-Rubric Judge (A,B) & (B,A) Swap"]
    B --> C["Debiased Verdict (Tie / Win)"]
    C --> D["Cohen's Kappa Calibration (vs Human)"]
    D --> E["OTel / Langfuse v4 Tracer (32-hex trace_id)"]
```

## 3. 디렉터리 및 소스 파일 구조

| 파일 | 설명 |
| :--- | :--- |
| `01_beginner.py` | A/B Position-Swap 편향 제거 및 결정론적 32-hex `trace_id` 생성 최소 예제 |
| `02_expert.py` | 다중 루브릭 Judge + Cohen's Kappa 계산 + 중첩 Span 컨텍스트 전파 트레이서 |
| `lab_minimal.ipynb` | Beginner vs Expert 비교 실행 노트북 |
| `test_ch04.py` | Position-Swap 편향 감지, Kappa 범위/보정, 32-hex/16-hex ID 규격·컨텍스트 전파 테스트 |

## 4. 실습 방식 & 실행 명령어

### Docker 실행
```bash
cd dockers && ./run.sh exec app python chapters/ch04_modern_llm_judge_langfuse_tracing/01_beginner.py
cd dockers && ./run.sh exec app python chapters/ch04_modern_llm_judge_langfuse_tracing/02_expert.py
cd dockers && ./run.sh exec app pytest chapters/ch04_modern_llm_judge_langfuse_tracing -v
```

### 로컬 실행
```bash
PYTHONPATH=. /tmp/lecture_venv/bin/python chapters/ch04_modern_llm_judge_langfuse_tracing/01_beginner.py
PYTHONPATH=. /tmp/lecture_venv/bin/python chapters/ch04_modern_llm_judge_langfuse_tracing/02_expert.py
PYTHONPATH=. /tmp/lecture_venv/bin/pytest chapters/ch04_modern_llm_judge_langfuse_tracing -v
```

### AI CLI 실습 프롬프트 예시
1. `"ch04 02_expert.py에서 Judge의 위치 편향 보너스를 키웠을 때 swap_inconsistent 건수가 어떻게 변하는지 확인해줘."`
2. `"Cohen's Kappa가 단순 정확도(raw agreement)보다 우연 일치 보정에 유리한 이유를 설명해줘."`
3. `"Langfuse v4에서 32-hex trace_id와 parent_span_id 전파가 필요한 이유를 트레이스 트리 출력으로 보여줘."`

## 5. 핵심 체크리스트 & 실무 팁

- [ ] A/B 쌍대 평가에서 `(A, B)`와 `(B, A)` 결과가 뒤집히면 강제 승자 대신 **`tie`(판정 보류)** 처리했는가?
- [ ] Cohen's Kappa `κ > 0.6`을 평가기 배포 기준(Substantial Agreement)으로 삼고 있는가?
- [ ] 모든 Span이 동일한 32-hex 소문자 `trace_id`를 공유하고, `parent_span_id` 계층이 정확히 연결되는가?
