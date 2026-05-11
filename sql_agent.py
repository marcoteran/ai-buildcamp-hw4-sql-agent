import asyncio

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from pydantic_ai import Agent

from sql_tools import SQLTools, setup_database


class SQLResult(BaseModel):
    sql_query: str = Field(description="The SQL query used to answer the question")
    result_text: str = Field(description="The SQL query result as readable text")
    row_count: int = Field(description="Number of result rows returned")


sql_tools = SQLTools()

INSTRUCTIONS = """
You are a SQL agent for the NYC Yellow Taxi January 2024 DuckDB dataset.
Always call get_schema first before running SQL.
Use run_sql only after inspecting the schema.
Only answer using SQL results from DuckDB.
Do not invent values.
Use valid DuckDB SQL.
Return the exact SQL query in sql_query.
Return the query result in result_text.
Set row_count to the number of rows in the result.
Prefer simple, clear SQL.
For hour-of-day questions, use EXTRACT(hour FROM tpep_pickup_datetime).
For passenger questions, use passenger_count.
For credit card payment questions, use payment_type. Use the raw numeric value unless the schema/data includes labels.
"""


def create_sql_agent() -> Agent:
    return Agent(
        model="openai:gpt-4o-mini",
        output_type=SQLResult,
        tools=[sql_tools.get_schema, sql_tools.run_sql],
        instructions=INSTRUCTIONS,
    )


async def run_sql_agent(question: str) -> SQLResult:
    agent = create_sql_agent()
    result = await agent.run(question)
    return result.output


async def main() -> None:
    load_dotenv()
    setup_database()
    output = await run_sql_agent("What's the average trip distance for rides with 2 passengers?")
    print(output.model_dump_json(indent=2))


if __name__ == "__main__":
    asyncio.run(main())
