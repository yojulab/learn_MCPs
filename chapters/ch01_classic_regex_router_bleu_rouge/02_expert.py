"""Expert demo: Compound regex failure analysis, BLEU-4 (BP), ROUGE-L (LCS) & Perplexity."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any

from shared.env_config import measure_latency, print_report, seed_everything


def _ngrams(tokens: list[str], n: int) -> Counter[tuple[str, ...]]:
    return Counter(tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1))


def compute_bleu4(reference: str, candidate: str) -> dict[str, float]:
    """Compute smoothed BLEU-4 with standard Brevity Penalty from scratch."""
    ref = reference.split()
    cand = candidate.split()
    if not cand or not ref:
        return {"bleu4": 0.0, "bp": 0.0}

    precisions: list[float] = []
    for n in range(1, 5):
        ref_ng = _ngrams(ref, n)
        cand_ng = _ngrams(cand, n)
        total = sum(cand_ng.values())
        if total == 0:
            precisions.append(1e-6)
            continue
        clipped = sum(min(cnt, ref_ng[ng]) for ng, cnt in cand_ng.items())
        # Add-1 smoothing for zero counts in short lecture sentences
        precisions.append((clipped + 1.0) / (total + 1.0))

    bp = 1.0 if len(cand) > len(ref) else math.exp(1.0 - len(ref) / len(cand))
    score = bp * math.exp(sum(math.log(p) for p in precisions) / 4.0)
    return {"bleu4": round(score, 4), "bp": round(bp, 4)}


def compute_rouge_l(reference: str, candidate: str) -> float:
    """Compute ROUGE-L F1 score using Longest Common Subsequence (LCS)."""
    ref = reference.split()
    cand = candidate.split()
    if not ref or not cand:
        return 0.0
    m, n = len(ref), len(cand)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if ref[i - 1] == cand[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    lcs = dp[m][n]
    prec = lcs / n
    rec = lcs / m
    if prec + rec == 0:
        return 0.0
    return round(2.0 * prec * rec / (prec + rec), 4)


def compute_perplexity(token_probs: list[float]) -> float:
    """Compute Perplexity = exp(-mean(log p_t))."""
    avg_nll = -sum(math.log(max(p, 1e-12)) for p in token_probs) / max(len(token_probs), 1)
    return round(math.exp(avg_nll), 4)


def regex_router_eval() -> dict[str, Any]:
    """Evaluate single-match regex router against multi-intent compound queries."""
    rules = [
        ("weather", r"날씨|기온"),
        ("calendar", r"일정|회의|캘린더"),
        ("fx", r"환율|달러"),
    ]
    cases = [
        ("오늘 서울 날씨 알려줘", {"weather"}),
        ("내일 회의 일정 조회해줘", {"calendar"}),
        ("서울 날씨 알려주고 내일 일정도 확인해줘", {"weather", "calendar"}),
        ("달러 환율 확인 후 오늘 회의 일정 변경해줘", {"fx", "calendar"}),
    ]
    exact_intent_hits = 0
    details = []
    for query, expected in cases:
        predicted = "fallback"
        for name, pattern in rules:
            if re.search(pattern, query):
                predicted = name
                break
        ok = {predicted} == expected
        exact_intent_hits += int(ok)
        details.append({"query": query, "expected": sorted(expected), "predicted": [predicted], "ok": ok})
    return {
        "exact_match_rate": round(exact_intent_hits / len(cases), 4),
        "compound_failures": sum(1 for d in details if len(d["expected"]) > 1 and not d["ok"]),
        "details": details,
    }


def run_expert() -> dict[str, Any]:
    """Run compound query failure analysis and lexical metric blind-spot benchmark."""
    seed_everything(42)
    with measure_latency("classic_eval") as timer:
        router = regex_router_eval()
        reference = "서울은 오늘 오전부터 맑고 낮 기온이 따뜻할 예정입니다"
        exact = reference
        paraphrase = "금일 수도 하늘이 화창하며 한낮에는 포근한 기온을 보입니다"
        short_cand = "서울은 맑고"

        bleu_exact = compute_bleu4(reference, exact)
        bleu_para = compute_bleu4(reference, paraphrase)
        bleu_short = compute_bleu4(reference, short_cand)
        rouge_exact = compute_rouge_l(reference, exact)
        rouge_para = compute_rouge_l(reference, paraphrase)
        ppl_confident = compute_perplexity([0.85, 0.90, 0.88, 0.92])
        ppl_uncertain = compute_perplexity([0.15, 0.22, 0.18, 0.25])

    return {
        "router": router,
        "bleu4_exact": bleu_exact["bleu4"],
        "bleu4_paraphrase": bleu_para["bleu4"],
        "bleu4_short_bp": bleu_short["bp"],
        "rouge_l_exact": rouge_exact,
        "rouge_l_paraphrase": rouge_para,
        "paraphrase_blind_spot_gap": round(rouge_exact - rouge_para, 4),
        "perplexity_confident": ppl_confident,
        "perplexity_uncertain": ppl_uncertain,
        "elapsed_ms": timer["elapsed_ms"],
    }


if __name__ == "__main__":
    print_report("ch01_expert", run_expert())
