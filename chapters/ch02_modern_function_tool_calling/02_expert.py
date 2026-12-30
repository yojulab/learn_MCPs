"""Expert demo: Tool Registry with idempotency keys, arg validation & error-feedback retry loop."""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Literal

from pydantic import BaseModel, Field, ValidationError

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.env_config import measure_latency, print_report, seed_everything
from shared.lecture_data import load_mcp_workspace_root, save_output_json


class WeatherArgs(BaseModel):
    city: str = Field(min_length=2)
    unit: Literal["celsius", "fahrenheit"] = "celsius"


class RefundArgs(BaseModel):
    order_id: str = Field(pattern=r"^ORD-\d{4}$")
    amount_krw: int = Field(gt=0, le=500_000)


class MetricsArgs(BaseModel):
    quarter: str = Field(pattern=r"^\d{4}-Q[1-4]$")


@dataclass
class ToolSpec:
    name: str
    description: str
    args_model: type[BaseModel]
    handler: Callable[[BaseModel], dict[str, Any]]
    idempotent: bool = False


class ToolRegistry:
    """Typed registry exporting OpenAI-style tool schemas with idempotent execution."""

    def __init__(self) -> None:
        self._tools: dict[str, ToolSpec] = {}
        self._idempotency_cache: dict[str, dict[str, Any]] = {}
        self.execution_counts: dict[str, int] = {}

    def register(self, spec: ToolSpec) -> None:
        self._tools[spec.name] = spec
        self.execution_counts[spec.name] = 0

    def export_schemas(self) -> list[dict[str, Any]]:
        return [
            {
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.args_model.model_json_schema(),
                },
            }
            for t in self._tools.values()
        ]

    def execute(
        self,
        tool_name: str,
        raw_args: dict[str, Any],
        idempotency_key: str | None = None,
    ) -> dict[str, Any]:
        if tool_name not in self._tools:
            return {"ok": False, "error_type": "unknown_tool", "message": f"Unknown tool: {tool_name}"}

        if idempotency_key and idempotency_key in self._idempotency_cache:
            return {
                "ok": True,
                "cached": True,
                "result": self._idempotency_cache[idempotency_key],
            }

        spec = self._tools[tool_name]
        try:
            args = spec.args_model.model_validate(raw_args)
        except ValidationError as exc:
            details = [f"{'.'.join(str(x) for x in e['loc'])}: {e['msg']}" for e in exc.errors()]
            return {
                "ok": False,
                "error_type": "validation_error",
                "message": "; ".join(details),
            }

        result = spec.handler(args)
        self.execution_counts[tool_name] += 1
        if idempotency_key:
            self._idempotency_cache[idempotency_key] = result
        return {"ok": True, "cached": False, "result": result}


def run_function_calling_loop(registry: ToolRegistry) -> dict[str, Any]:
    """Simulate an agent retrying once after structured validation error feedback."""
    trace: list[dict[str, Any]] = []
    # Attempt 1: invalid order_id and negative amount
    first = registry.execute("issue_refund", {"order_id": "BAD", "amount_krw": -100}, idempotency_key="idem-001")
    trace.append({"step": 1, "response": first})

    # Attempt 2: model repairs arguments from structured feedback
    second = registry.execute("issue_refund", {"order_id": "ORD-1024", "amount_krw": 45000}, idempotency_key="idem-001")
    trace.append({"step": 2, "response": second})

    # Attempt 3: duplicate call with same idempotency key -> served from cache (no double refund!)
    dup = registry.execute("issue_refund", {"order_id": "ORD-1024", "amount_krw": 45000}, idempotency_key="idem-001")
    trace.append({"step": 3, "response": dup})

    # Attempt 4: read Q4 metrics from workspace fixture
    metrics_call = registry.execute("get_quarterly_metrics", {"quarter": "2026-Q4"})
    trace.append({"step": 4, "response": metrics_call})

    return {
        "trace": trace,
        "recovered_on_step2": second["ok"] is True,
        "duplicate_prevented": dup.get("cached") is True,
        "actual_refund_executions": registry.execution_counts["issue_refund"],
        "metrics_loaded_ok": metrics_call["ok"] is True,
    }


def run_expert() -> dict[str, Any]:
    """Build ToolRegistry, export schemas, and verify retry + idempotency guarantees."""
    seed_everything(42)
    ws = load_mcp_workspace_root()
    q4_data = json.loads((ws / "metrics_q4.json").read_text(encoding="utf-8"))

    reg = ToolRegistry()
    reg.register(
        ToolSpec(
            name="get_weather",
            description="도시별 현재 날씨 조회",
            args_model=WeatherArgs,
            handler=lambda a: {"city": a.city, "temp_c": 18, "unit": a.unit},
            idempotent=True,
        )
    )
    reg.register(
        ToolSpec(
            name="issue_refund",
            description="주문 번호 기반 환불 실행",
            args_model=RefundArgs,
            handler=lambda a: {"order_id": a.order_id, "refunded_krw": a.amount_krw, "status": "completed"},
            idempotent=False,
        )
    )
    reg.register(
        ToolSpec(
            name="get_quarterly_metrics",
            description="분기별 MCP 운영 지표 조회",
            args_model=MetricsArgs,
            handler=lambda a: q4_data if a.quarter == q4_data["quarter"] else {"quarter": a.quarter, "status": "not_found"},
            idempotent=True,
        )
    )
    with measure_latency("tool_calling") as timer:
        schemas = reg.export_schemas()
        loop_res = run_function_calling_loop(reg)
        unknown_res = reg.execute("delete_all_data", {})

    result = {
        "schema_count": len(schemas),
        "schemas": [s["function"]["name"] for s in schemas],
        "unknown_tool_blocked": unknown_res["ok"] is False,
        **loop_res,
        "elapsed_ms": timer["elapsed_ms"],
    }
    out_path = save_output_json("ch02_tool_calling.json", result)
    result["output_file"] = str(out_path.relative_to(_REPO_ROOT))
    return result


if __name__ == "__main__":
    print_report("ch02_expert", run_expert())
