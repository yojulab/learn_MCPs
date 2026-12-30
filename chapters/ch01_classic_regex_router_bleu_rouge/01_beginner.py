"""Beginner demo: Regex intent router & minimal BLEU-1 on disk eval pairs."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.env_config import print_report, seed_everything
from shared.lecture_data import load_eval_pairs


def route_intent(query: str) -> str:
    """First-match regex router (fails on compound queries)."""
    if re.search(r"날씨|기온", query):
        return "weather"
    if re.search(r"일정|캘린더|회의", query):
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
    """Run minimal regex router and lexical overlap demo using chatbot_eval_pairs.jsonl."""
    seed_everything(42)
    pairs = load_eval_pairs()
    single_case = pairs[0]
    compound_case = pairs[2]

    single = route_intent(single_case["query"])
    compound = route_intent(compound_case["query"])
    exact_score = bleu1(single_case["reference"], single_case["reference"])
    para_score = bleu1(single_case["reference"], single_case["paraphrase"])
    return {
        "dataset_size": len(pairs),
        "single_route": single,
        "compound_route": compound,
        "missed_second_intent": compound == "weather" and len(compound_case["expected_intents"]) > 1,
        "bleu1_exact": exact_score,
        "bleu1_paraphrase": para_score,
    }


if __name__ == "__main__":
    print_report("ch01_beginner", run_beginner())
