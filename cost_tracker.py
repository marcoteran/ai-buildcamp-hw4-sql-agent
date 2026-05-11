import json
from pathlib import Path
from typing import Any

COST_FILE = Path(".costs.jsonl")

MODEL_PRICES = {
    "openai:gpt-4o-mini": {
        "input": 0.15,
        "output": 0.60,
    }
}


def reset_cost_file() -> None:
    COST_FILE.write_text("", encoding="utf-8")


def _usage_from_result(result: Any):
    if result is None or not hasattr(result, "usage"):
        return None
    usage = result.usage
    if callable(usage):
        usage = usage()
    return usage


def capture_usage(model: str, result) -> None:
    usage = _usage_from_result(result)
    if usage is None:
        print("Warning: usage is not available for this result.")
        return

    input_tokens = getattr(usage, "input_tokens", 0) or 0
    output_tokens = getattr(usage, "output_tokens", 0) or 0
    if not input_tokens and not output_tokens:
        print("Warning: usage did not include token counts.")
        return

    prices = MODEL_PRICES.get(model, {"input": 0.0, "output": 0.0})
    input_cost = input_tokens * prices["input"] / 1_000_000
    output_cost = output_tokens * prices["output"] / 1_000_000
    record = {
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cost_usd": input_cost + output_cost,
    }
    with COST_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record) + "\n")


def display_total_usage() -> None:
    if not COST_FILE.exists():
        print("No cost usage recorded.")
        return

    total_input = 0
    total_output = 0
    total_cost = 0.0
    for line in COST_FILE.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        total_input += record.get("input_tokens", 0)
        total_output += record.get("output_tokens", 0)
        total_cost += record.get("cost_usd", 0.0)

    print(
        f"Total LLM usage: input_tokens={total_input}, "
        f"output_tokens={total_output}, cost_usd=${total_cost:.6f}"
    )
