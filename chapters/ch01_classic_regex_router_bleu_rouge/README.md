# Ch01 — Classic Regex Router & BLEU/ROUGE/Perplexity

`data/eval/chatbot_eval_pairs.jsonl` (20건)을 로드하여 단일 매칭 정규식 라우터의 복합 질의 실패율과 BLEU-4(BP), ROUGE-L(LCS), Perplexity의 패러프레이즈 사각지대를 정량 평가합니다.

## 실행
```bash
env -u PYTHONPATH /tmp/lecture_venv/bin/python chapters/ch01_classic_regex_router_bleu_rouge/01_beginner.py
env -u PYTHONPATH /tmp/lecture_venv/bin/python chapters/ch01_classic_regex_router_bleu_rouge/02_expert.py
```

## 산출물
- `data/outputs/ch01_classic_eval.json`
