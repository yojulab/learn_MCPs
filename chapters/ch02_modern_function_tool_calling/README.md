# Ch02 — Modern Pydantic Function / Tool Calling

Pydantic 모델로부터 OpenAI 호환 JSON Schema를 자동 추출하고, 미등록 도구 차단·구조화 검증 에러 기반 재시도·`idempotency_key` 중복 실행 방지 루프 및 `metrics_q4.json` 조회 도구를 검증합니다.

## 실행
```bash
env -u PYTHONPATH /tmp/lecture_venv/bin/python chapters/ch02_modern_function_tool_calling/01_beginner.py
env -u PYTHONPATH /tmp/lecture_venv/bin/python chapters/ch02_modern_function_tool_calling/02_expert.py
```

## 산출물
- `data/outputs/ch02_tool_calling.json`
