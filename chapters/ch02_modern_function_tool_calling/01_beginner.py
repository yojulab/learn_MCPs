"""Beginner demo: Minimal Pydantic Tool Registry with JSON Schema export."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Callable

from pydantic import BaseModel, Field

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.env_config import print_report, seed_everything


class WeatherArgs(BaseModel):
    city: str = Field(description="도시 이름")
    unit: str = Field(default="celsius", description="온도 단위")


def get_weather(args: WeatherArgs) -> dict[str, Any]:
    return {"city": args.city, "temp": 19, "unit": args.unit}


def run_beginner() -> dict[str, Any]:
    """Register one typed tool, export JSON schema, and invoke it."""
    seed_everything(42)
    registry: dict[str, tuple[type[BaseModel], Callable[[Any], dict[str, Any]]]] = {
        "get_weather": (WeatherArgs, get_weather),
    }
    schema_cls, handler = registry["get_weather"]
    validated = schema_cls.model_validate({"city": "Seoul"})
    result = handler(validated)
    return {
        "tool_schema": {
            "name": "get_weather",
            "parameters": schema_cls.model_json_schema(),
        },
        "call_result": result,
    }


if __name__ == "__main__":
    print_report("ch02_beginner", run_beginner())
