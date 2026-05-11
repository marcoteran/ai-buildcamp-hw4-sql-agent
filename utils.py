from dataclasses import dataclass
from typing import Any


@dataclass
class ToolCall:
    name: str
    args: dict


def collect_tools(messages) -> list[ToolCall]:
    """
    Extract real tool calls from PydanticAI message history.
    Ignore any internal final_result tool calls used for structured output.
    """
    calls: list[ToolCall] = []
    for message in messages:
        for part in getattr(message, "parts", []):
            if getattr(part, "part_kind", None) != "tool-call":
                continue
            name = getattr(part, "tool_name", "")
            if name in {"final_result", "final_result_SQLResult"}:
                continue
            args = part.args_as_dict() if hasattr(part, "args_as_dict") else getattr(part, "args", {})
            calls.append(ToolCall(name=name, args=args or {}))
    return calls


def closest_option(value: float, options: list[Any]) -> Any:
    return min(options, key=lambda option: abs(float(str(option).replace(",", "")) - float(value)))
