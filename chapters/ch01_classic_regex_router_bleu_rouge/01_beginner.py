"""Beginner demo: Regex intent router & minimal BLEU-1 / ROUGE-L."""

from __future__ import annotations

import re
from typing import Any

from shared.env_config import print_report, seed_everything


def route_intent(query: str) -> str:
    """First-match regex router (fails on compound queries)."""
    if re.search(r"날씨|기온", query):
        return "weather"
    if re.search(r"일정|캘린더", query):
        return "calendar"
    if re.search(r"환율|달러", query):
        return "fx"
    return "fallback"


def bleu1(reference: str, candidate: str) -> float:
    ref_toks = reference.split()
    cand_toks = candidate.split()
    if not cand_toks:
        return 0.0
    hits = sum(1 for tok in cand_toks if tok in ref_toks)
    return round(hits / len(cand_toks), 4)


def run_beginner() -> dict[str, Any]:
    """Run minimal regex router and lexical overlap demo."""
    seed_everything(42)
    single = route_intent("오늘 서울 날씨 어때?")
    compound = route_intent("서울 날씨 알려주고 내일 일정도 조회해줘")
    exact_score = bleu1("오늘 서울은 맑고 따뜻합니다", "오늘 서울은 맑고 따뜻합니다")
    para_score = bleu1("오늘 서울은 맑고 따뜻합니다", "금일 수도 날씨가 화창하고 포근해요")
    return {
        "single_route": single,
        "compound_route": compound,
        "missed_second_intent": compound == "weather",
        "bleu1_exact": exact_score,
        "bleu1_paraphrase": para_score,
    }


if __name__ == "__main__":
    print_report("ch01_beginner", run_beginner())
