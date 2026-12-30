# ch01_classic_regex_router_bleu_rouge

## 1. 단원 학습 목표 & 아키텍처 위치

- 정규식 인텐트 라우터 챗봇을 구현하고 **복합 질의(Compound Query)** 에서 단일 분기만 매칭되는 한계를 확인합니다.
- **BLEU-4(with Brevity Penalty)**, **ROUGE-L(LCS)**, **Perplexity**를 외부 라이브러리 없이 직접 구현합니다.
- 의미가 동일하지만 어휘가 다른 **패러프레이즈(Paraphrase) 사각지대**에서 n-gram 지표가 급락함을 수치로 증명합니다.

## 2. 아키텍처 / 파이프라인 다이어그램 (Mermaid)

```mermaid
flowchart LR
    A["사용자 질의 (단일 / 복합)"] --> B["Regex Intent Router"]
    B --> C["실패 사례 (복합 질의 누락)"]
    D["참조문 vs 생성문 (Exact / Paraphrase)"] --> E["BLEU-4 · ROUGE-L · Perplexity"]
    E --> F["패러프레이즈 사각지대 리포트"]
```

## 3. 디렉터리 및 소스 파일 구조

| 파일 | 설명 |
| :--- | :--- |
| `01_beginner.py` | 단순 Regex 라우터 및 BLEU-1 / ROUGE-L 최소 구현 |
| `02_expert.py` | 복합 질의 실패 분석 + BLEU-4(BP) + ROUGE-L(LCS) + Perplexity + 패러프레이즈 벤치마크 |
| `lab_minimal.ipynb` | Beginner vs Expert 비교 실행 노트북 |
| `test_ch01.py` | 복합 질의 실패 검출, BLEU/ROUGE 범위, 패러프레이즈 점수 하락 불변식 테스트 |

## 4. 실습 방식 & 실행 명령어

### Docker 실행
```bash
cd dockers && ./run.sh exec app python chapters/ch01_classic_regex_router_bleu_rouge/01_beginner.py
cd dockers && ./run.sh exec app python chapters/ch01_classic_regex_router_bleu_rouge/02_expert.py
cd dockers && ./run.sh exec app pytest chapters/ch01_classic_regex_router_bleu_rouge -v
```

### 로컬 실행
```bash
PYTHONPATH=. /tmp/lecture_venv/bin/python chapters/ch01_classic_regex_router_bleu_rouge/01_beginner.py
PYTHONPATH=. /tmp/lecture_venv/bin/python chapters/ch01_classic_regex_router_bleu_rouge/02_expert.py
PYTHONPATH=. /tmp/lecture_venv/bin/pytest chapters/ch01_classic_regex_router_bleu_rouge -v
```

### AI CLI 실습 프롬프트 예시
1. `"ch01 02_expert.py에서 Brevity Penalty가 짧은 후보 문장 점수를 얼마나 깎는지 확인해줘."`
2. `"복합 질의 '서울 날씨 알려주고 내일 일정 조회해줘'에서 Regex 라우터가 누락한 인텐트를 설명해줘."`
3. `"BLEU-4가 패러프레이즈에 취약한 이유와 LLM-as-a-Judge(ch04)가 필요한 이유를 비교해줘."`

## 5. 핵심 체크리스트 & 실무 팁

- [ ] Regex `if/elif` 라우터는 두 개 이상의 도구를 요구하는 복합 질의에서 **두 번째 의도를 조용히 버린다**.
- [ ] BLEU는 정밀도(Precision) 중심이므로 **Brevity Penalty(BP)** 가 없으면 짧은 문장이 부당하게 높은 점수를 받는다.
- [ ] ROUGE-L은 LCS(최장 공통 부분 수열) 기반이지만 **동의어/패러프레이즈**를 인식하지 못한다.
