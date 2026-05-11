import os
import re
import urllib.request

import duckdb

DATA_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet"
PARQUET_FILE = "yellow_tripdata_2024-01.parquet"

con = duckdb.connect("taxi.db")


def setup_database():
    """Download the parquet file and load it into DuckDB."""
    if not os.path.exists(PARQUET_FILE):
        print(f"Downloading {DATA_URL}...")
        urllib.request.urlretrieve(DATA_URL, PARQUET_FILE)

    con.execute(f"""
        CREATE TABLE IF NOT EXISTS trips AS
        SELECT * FROM '{PARQUET_FILE}'
    """)
    count = con.execute("SELECT COUNT(*) FROM trips").fetchone()[0]
    print(f"Loaded {count} rows")
    return count


def _format_rows(columns: list[str], rows: list[tuple]) -> str:
    if not columns:
        return "(no columns)"

    values = [[str(value) for value in row] for row in rows]
    widths = [
        max(len(column), *(len(row[index]) for row in values)) if values else len(column)
        for index, column in enumerate(columns)
    ]
    header = " | ".join(column.ljust(widths[index]) for index, column in enumerate(columns))
    divider = "-+-".join("-" * width for width in widths)
    body = [
        " | ".join(value.ljust(widths[index]) for index, value in enumerate(row))
        for row in values
    ]
    return "\n".join([header, divider, *body])


class SQLTools:
    def get_schema(self) -> str:
        """
        Return the schema of the trips table.
        It should run DESCRIBE trips and return a text table with column names and types.
        """
        try:
            setup_database()
            cursor = con.execute("DESCRIBE trips")
            rows = cursor.fetchall()
            columns = [description[0] for description in cursor.description]
            return _format_rows(columns, rows)
        except Exception as exc:
            return f"Error getting schema: {exc}"

    def run_sql(self, query: str) -> str:
        """
        Execute a SQL query against DuckDB and return results as text.
        It should return column headers + rows.
        Limit display to 50 rows.
        It should be safe enough for this homework: reject queries that are clearly destructive
        such as DROP, DELETE, UPDATE, INSERT, ALTER, CREATE.
        """
        setup_database()
        query_text = query.strip().rstrip(";")
        destructive = r"\b(drop|delete|update|insert|alter|create|truncate|replace|attach|detach)\b"
        if re.search(destructive, query_text, flags=re.IGNORECASE):
            return "Error: destructive SQL statements are not allowed for this homework."
        if not re.match(r"^\s*(select|with|describe)\b", query_text, flags=re.IGNORECASE):
            return "Error: only SELECT, WITH, and DESCRIBE queries are allowed."

        try:
            cursor = con.execute(f"SELECT * FROM ({query_text}) AS homework_query LIMIT 50")
            rows = cursor.fetchall()
            columns = [description[0] for description in cursor.description]
            return _format_rows(columns, rows)
        except Exception as exc:
            return f"Error running SQL: {exc}"


def direct_count_rows() -> int:
    setup_database()
    return con.execute("SELECT COUNT(*) FROM trips").fetchone()[0]


def direct_average_trip_distance_two_passengers() -> float:
    setup_database()
    return con.execute(
        "SELECT AVG(trip_distance) FROM trips WHERE passenger_count = 2"
    ).fetchone()[0]


def direct_count_more_than_five_passengers() -> int:
    setup_database()
    return con.execute(
        "SELECT COUNT(*) FROM trips WHERE passenger_count > 5"
    ).fetchone()[0]


def direct_highest_average_fare_hour() -> tuple[int, float]:
    setup_database()
    row = con.execute("""
        SELECT
            EXTRACT(hour FROM tpep_pickup_datetime)::INTEGER AS pickup_hour,
            AVG(fare_amount) AS average_fare
        FROM trips
        GROUP BY pickup_hour
        ORDER BY average_fare DESC
        LIMIT 1
    """).fetchone()
    return row[0], row[1]


def direct_zero_passenger_column_name() -> str:
    return "passenger_count"
