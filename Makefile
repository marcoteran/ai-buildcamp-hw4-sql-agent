run:
	uv run python sql_agent.py

tests:
	uv run pytest

tests-s:
	uv run pytest -s

tests-parallel:
	uv run pytest -n 4 -s
