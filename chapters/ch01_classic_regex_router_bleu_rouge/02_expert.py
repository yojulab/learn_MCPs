"""Expert demo: Compound regex failure analysis, BLEU-4 (BP), ROUGE-L (LCS) & Perplexity."""

from __future__ import annotations

import math
import re
import sys
from collections import Counter
from typing import Any
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.env_config import measure_latency, print_report, seed_everything
from shared.lecture_data import load_eval_pairs, save_output_json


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


def regex_router_eval(pairs: list[dict[str, Any]]) -> dict[str, Any]:
    """Evaluate single-match regex router against all eval pairs (incl. compound queries)."""
    rules = [
        ("weather", r"날씨|기온"),
        ("calendar", r"일정|회의|캘린더"),
        ("fx", r"환율|달러"),
        ("policy", r"정책|규정"),
        ("metrics", r"지표|매출"),
        ("mcp", r"MCP|JSON-RPC"),
        ("eval", r"평가|Kappa|Langfuse|Position-Swap"),
        ("tools", r"도구|멱등성"),
    ]
    exact_intent_hits = 0
    details = []
    for row in pairs:
        query = row["query"]
        expected = set(row["expected_intents"])
        predicted = "fallback"
        for name, pattern in rules:
            if re.search(pattern, query):
                predicted = name
                break
        ok = {predicted} == expected
        exact_intent_hits += int(ok)
        details.append(
            {
                "id": row["id"],
                "query": query,
                "expected": sorted(expected),
                "predicted": [predicted],
                "is_compound": bool(row["is_compound"]),
                "ok": ok,
            }
        )
    return {
        "total_queries": len(pairs),
        "exact_match_rate": round(exact_intent_hits / max(len(pairs), 1), 4),
        "compound_total": sum(1 for d in details if d["is_compound"]),
        "compound_failures": sum(1 for d in details if d["is_compound"] and not d["ok"]),
        "details": details,
    }


def run_expert() -> dict[str, Any]:
    """Run compound query failure analysis and lexical metric blind-spot benchmark on disk dataset."""
    seed_everything(42)
    pairs = load_eval_pairs()
    with measure_latency("classic_eval") as timer:
        router = regex_router_eval(pairs)
        bleu_exact_scores = []
        bleu_para_scores = []
        bleu_short_bps = []
        rouge_exact_scores = []
        rouge_para_scores = []
        ppl_conf_scores = []
        ppl_unc_scores = []
        per_item = []
        for row in pairs:
            ref = row["reference"]
            b_ex = compute_bleu4(ref, ref)
            b_pa = compute_bleu4(ref, row["paraphrase"])
            b_sh = compute_bleu4(ref, row["short_candidate"])
            r_ex = compute_rouge_l(ref, ref)
            r_pa = compute_rouge_l(ref, row["paraphrase"])
            p_c = compute_perplexity(row["token_probs_confident"])
            p_u = compute_perplexity(row["token_probs_uncertain"])
            bleu_exact_scores.append(b_ex["bleu4"])
            bleu_para_scores.append(b_pa["bleu4"])
            bleu_short_bps.append(b_sh["bp"])
            rouge_exact_scores.append(r_ex)
            rouge_para_scores.append(r_pa)
            ppl_conf_scores.append(p_c)
            ppl_unc_scores.append(p_u)
            per_item.append(
                {
                    "id": row["id"],
                    "bleu4_exact": b_ex["bleu4"],
                    "bleu4_paraphrase": b_pa["bleu4"],
                    "bleu4_short_bp": b_sh["bp"],
                    "rouge_l_paraphrase": r_pa,
                }
            )

    n = max(len(pairs), 1)
    bleu4_exact = round(sum(bleu_exact_scores) / n, 4)
    bleu4_para = round(sum(bleu_para_scores) / n, 4)
    bleu4_short_bp = round(sum(bleu_short_bps) / n, 4)
    rouge_exact = round(sum(rouge_exact_scores) / n, 4)
    rouge_para = round(sum(rouge_para_scores) / n, 4)
    ppl_conf = round(sum(ppl_conf_scores) / n, 4)
    ppl_unc = round(sum(ppl_unc_scores) / n, 4)

    result = {
        "dataset_size": len(pairs),
        "router": router,
        "bleu4_exact": bleu4_exact,
        "bleu4_paraphrase": bleu4_para,
        "bleu4_short_bp": bleu4_short_bp,
        "rouge_l_exact": rouge_exact,
        "rouge_l_paraphrase": rouge_para,
        "paraphrase_blind_spot_gap": round(rouge_exact - rouge_para, 4),
        "perplexity_confident": ppl_conf,
        "perplexity_uncertain": ppl_unc,
        "sample_metrics": per_item[:5],
        "elapsed_ms": timer["elapsed_ms"],
    }
    out_path = save_output_json("ch01_classic_eval.json", result)
    result["output_file"] = str(out_path.relative_to(_REPO_ROOT))
    return result


if __name__ == "__main__":
    print_report("ch01_expert", run_expert())
