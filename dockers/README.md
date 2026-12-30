# Docker 실행 가이드 (`learn_MCPs`)

## 빠른 시작

```bash
cd dockers
chmod +x run.sh
./run.sh --profile app up -d --build
./run.sh exec app python -m shared.lecture_data
./run.sh exec app pytest -v
```

## 데이터 볼륨 및 산출물

- 커밋된 오프라인 실습 데이터: `data/eval/`, `data/mcp_workspace/`
- 실행 산출물(Git 무시): `data/outputs/` (`ch01_classic_eval.json`, `ch02_tool_calling.json`, `ch03_mcp_session.json`, `ch04_traces.jsonl`)

## 선택 프로필

- `app` (기본): 오프라인/CPU 실습 환경 (`Dockerfile.app`)
- `ollama`: 선택적 로컬 LLM 서버 (`ollama/ollama:latest`)
- `langfuse`: 선택적 Langfuse 관측 서버 (`http://langfuse:3000`)

## 문제 해결

- `.env.docker` 누락 오류: `dockers/.env.docker` 파일 존재 여부를 확인하세요.
- `PYTHONPATH` import 오류: 각 챕터 스크립트 상단에 `_REPO_ROOT` `sys.path` 부트스트랩이 포함되어 있어 `env -u PYTHONPATH` 상태에서도 실행됩니다.
