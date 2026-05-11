from pydantic import BaseModel, Field
from pydantic_ai import Agent

from utils import collect_tools


class JudgeCriterion(BaseModel):
    criterion_description: str
    passed: bool
    judgement: str


class JudgeFeedback(BaseModel):
    criteria: list[JudgeCriterion]
    feedback: str


JUDGE_INSTRUCTIONS = """
You are an exacting but practical evaluator for a SQL homework test.
Evaluate the final structured SQLResult, the extracted SQL agent tool calls,
and the natural language criteria.
Pass a criterion only when the provided result and tool history support it.
"""


def create_judge_agent() -> Agent:
    return Agent(
        model="openai:gpt-4o-mini",
        output_type=JudgeFeedback,
        instructions=JUDGE_INSTRUCTIONS,
    )


async def assert_criteria(agent_result, criteria: list[str]) -> JudgeFeedback:
    output = getattr(agent_result, "output", agent_result)
    messages = agent_result.all_messages() if hasattr(agent_result, "all_messages") else []
    tools = collect_tools(messages)
    judge = create_judge_agent()
    prompt = {
        "sql_result": output.model_dump() if hasattr(output, "model_dump") else str(output),
        "tool_calls": [tool.__dict__ for tool in tools],
        "criteria": criteria,
    }
    result = await judge.run(str(prompt))
    feedback = result.output
    failures = [criterion for criterion in feedback.criteria if not criterion.passed]
    assert not failures, "\n".join(
        f"{failure.criterion_description}: {failure.judgement}" for failure in failures
    )
    return feedback
