# Ch04 — Modern LLM-as-a-Judge & Langfuse v4 Tracing

`data/eval/chatbot_eval_pairs.jsonl` (20건)에 대해 `(A,B)/(B,A)` Position-Swap 편향 제거 평가와 Cohen's Kappa 일치도를 계산하고, 결정론적 32-hex `trace_id` 를 공유하는 span 트리를 JSONL로 기록합니다.

## 실행
```bash
env -u PYTHONPATH /tmp/lecture_venv/bin/python chapters/ch04_modern_llm_judge_langfuse_tracing/01_beginner.py
env -u PYTHONPATH /tmp/lecture_venv/bin/python chapters/ch04_modern_llm_judge_langfuse_tracing/02_expert.py
```

## 산출물
- `data/outputs/ch04_traces.jsonl`
