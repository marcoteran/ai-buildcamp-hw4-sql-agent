# Homework 4: SQL Agent + Testing

This project builds a PydanticAI SQL agent for the NYC Yellow Taxi January 2024 dataset using DuckDB. The agent inspects the database schema, runs SQL through a guarded tool, and returns structured answers with the query, readable results, and row counts.

## Files

- `sql_tools.py`: DuckDB setup, SQL tools, and direct answer verification helpers.
- `sql_agent.py`: PydanticAI SQL agent using `openai:gpt-4o-mini`.
- `utils.py`: Tool-call extraction and multiple-choice matching helpers.
- `judge.py`: LLM judge for rubric-style criteria.
- `test_agent.py`: pytest and pytest-asyncio test suite.
- `cost_tracker.py`: JSONL token and cost tracking.
- `conftest.py`: pytest startup and shutdown hooks.
- `Makefile`: convenience commands.

## Setup

Create a `.env` file with your OpenAI API key:

```powershell
OPENAI_API_KEY=your_api_key_here
```

Install dependencies with uv:

```powershell
uv sync
```

## Database Setup

The first run downloads `yellow_tripdata_2024-01.parquet` and creates `taxi.db`:

```powershell
uv run python -c "from sql_tools import setup_database; setup_database()"
```

## Run The Agent

```powershell
uv run python sql_agent.py
```

## Run Tests

```powershell
uv run pytest -s
```

Other test commands:

```powershell
make tests
make tests-s
make tests-parallel
```

## Submission

Submit the public GitHub repository URL for this homework repository as the Homework URL. Do not submit a capstone repository URL.
