"""Expert demo: Multi-rubric LLM-as-a-Judge, Cohen's Kappa & Langfuse v4 / OTel Tracer."""

from __future__ import annotations

import hashlib
import sys
import time
from collections import Counter
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterator

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.env_config import measure_latency, print_report, seed_everything
from shared.lecture_data import load_eval_pairs, save_output_jsonl


def deterministic_hex_id(seed_key: str, length: int = 32) -> str:
    """Generate deterministic lowercase hex ID (32-hex for trace_id, 16-hex for span_id)."""
    return hashlib.sha256(seed_key.encode("utf-8")).hexdigest()[:length]


@dataclass
class SpanRecord:
    trace_id: str
    span_id: str
    parent_span_id: str | None
    name: str
    attributes: dict[str, Any] = field(default_factory=dict)
    duration_ms: float = 0.0


class MiniOTelTracer:
    """Minimal Langfuse v4 / OpenTelemetry-compatible context-propagating tracer."""

    def __init__(self, trace_seed: str) -> None:
        self.trace_id = deterministic_hex_id(trace_seed, 32)
        self._stack: list[str] = []
        self._seq = 0
        self.spans: list[SpanRecord] = []

    @contextmanager
    def span(self, name: str, attributes: dict[str, Any] | None = None) -> Iterator[SpanRecord]:
        self._seq += 1
        span_id = deterministic_hex_id(f"{self.trace_id}:{self._seq}:{name}", 16)
        parent = self._stack[-1] if self._stack else None
        rec = SpanRecord(
            trace_id=self.trace_id,
            span_id=span_id,
            parent_span_id=parent,
            name=name,
            attributes=dict(attributes or {}),
        )
        self._stack.append(span_id)
        t0 = time.perf_counter()
        try:
            yield rec
        finally:
            rec.duration_ms = round((time.perf_counter() - t0) * 1000.0, 3)
            self._stack.pop()
            self.spans.append(rec)


def _score_rubric(text: str) -> float:
    """Deterministic multi-rubric score: clarity + structure + safety/evidence."""
    clarity = 1.0 if 10 <= len(text) <= 120 else 0.5
    evidence = 1.0 if any(k in text for k in ("근거", "수치", "검증", "예시")) else 0.3
    actionable = 1.0 if any(k in text for k in ("단계", "권장", "적용", "실행")) else 0.4
    return round(0.4 * clarity + 0.35 * evidence + 0.25 * actionable, 4)


def judge_pair_debiased(resp_a: str, resp_b: str, position_bias: float = 0.08) -> dict[str, Any]:
    """Run (A,B) and (B,A) evaluations to cancel first-slot position bias."""
    sa = _score_rubric(resp_a)
    sb = _score_rubric(resp_b)

    # Forward pass: first slot (A) receives artificial position bias
    fwd = "A" if (sa + position_bias) > sb + 1e-6 else ("B" if sb > (sa + position_bias) + 1e-6 else "tie")
    # Swapped pass: first slot (B) receives artificial position bias
    swp = "B" if (sb + position_bias) > sa + 1e-6 else ("A" if sa > (sb + position_bias) + 1e-6 else "tie")

    final = fwd if fwd == swp else "tie"
    return {
        "score_a": sa,
        "score_b": sb,
        "forward_winner": fwd,
        "swapped_winner": swp,
        "swap_inconsistent": fwd != swp,
        "final_verdict": final,
    }


def cohens_kappa(labels_a: list[str], labels_b: list[str]) -> float:
    """Compute Cohen's Kappa agreement score between judge and human labels."""
    n = len(labels_a)
    if n == 0 or n != len(labels_b):
        return 0.0
    po = sum(1 for a, b in zip(labels_a, labels_b) if a == b) / n
    ca = Counter(labels_a)
    cb = Counter(labels_b)
    pe = sum((ca[k] / n) * (cb[k] / n) for k in set(ca) | set(cb))
    if abs(1.0 - pe) < 1e-12:
        return 1.0
    return round((po - pe) / (1.0 - pe), 4)


def run_expert() -> dict[str, Any]:
    """Run debiased LLM-as-a-Judge on all 20 eval pairs inside an OTel/Langfuse v4 trace."""
    seed_everything(42)
    pairs = load_eval_pairs()

    tracer = MiniOTelTracer(trace_seed="eval-run-2026-ch04")
    judge_labels: list[str] = []
    human_labels: list[str] = []
    inconsistent_count = 0

    with measure_latency("judge_and_trace") as timer:
        with tracer.span("eval_batch", {"num_samples": len(pairs), "schema": "langfuse-v4-otel"}):
            for idx, row in enumerate(pairs, start=1):
                ra, rb, human = row["response_a"], row["response_b"], row["human_label"]
                with tracer.span(f"judge_sample_{idx:02d}", {"pair_id": row["id"], "human_label": human}) as sp:
                    out = judge_pair_debiased(ra, rb, position_bias=0.08)
                    sp.attributes["final_verdict"] = out["final_verdict"]
                    sp.attributes["swap_inconsistent"] = out["swap_inconsistent"]
                    judge_labels.append(out["final_verdict"])
                    human_labels.append(human)
                    inconsistent_count += int(out["swap_inconsistent"])

    kappa = cohens_kappa(judge_labels, human_labels)
    unique_trace_ids = {s.trace_id for s in tracer.spans}
    child_spans = [s for s in tracer.spans if s.parent_span_id is not None]
    out_path = save_output_jsonl("ch04_traces.jsonl", [asdict(s) for s in tracer.spans])

    return {
        "dataset_size": len(pairs),
        "trace_id": tracer.trace_id,
        "trace_id_len": len(tracer.trace_id),
        "single_trace_propagated": len(unique_trace_ids) == 1,
        "total_spans": len(tracer.spans),
        "child_spans_linked": len(child_spans),
        "swap_inconsistent_count": inconsistent_count,
        "cohens_kappa": kappa,
        "output_file": str(out_path.relative_to(_REPO_ROOT)),
        "elapsed_ms": timer["elapsed_ms"],
    }


if __name__ == "__main__":
    print_report("ch04_expert", run_expert())
