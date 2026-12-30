"""Beginner demo: A/B Position-Swap judge debiasing & deterministic 32-hex trace_id."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.env_config import print_report, seed_everything


def make_trace_id(seed_key: str) -> str:
    """Create a Langfuse v4 / OTel-compatible deterministic 32-char lowercase hex trace_id."""
    return hashlib.sha256(seed_key.encode("utf-8")).hexdigest()[:32]


def debiased_verdict(forward_winner: str, swapped_winner: str) -> str:
    """Return consistent winner across (A,B) and (B,A) runs, else 'tie'."""
    if forward_winner == swapped_winner:
        return forward_winner
    return "tie"


def run_beginner() -> dict[str, Any]:
    """Run minimal position-swap debiasing and trace ID check."""
    seed_everything(42)
    trace_id = make_trace_id("req-2026-0001")
    return {
        "trace_id": trace_id,
        "trace_id_len": len(trace_id),
        "consistent_win": debiased_verdict("A", "A"),
        "position_biased_tie": debiased_verdict("A", "B"),
    }


if __name__ == "__main__":
    print_report("ch04_beginner", run_beginner())
