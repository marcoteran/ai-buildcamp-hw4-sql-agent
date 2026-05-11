import pytest
from dotenv import load_dotenv

from cost_tracker import capture_usage
from judge import assert_criteria
from sql_agent import create_sql_agent
from sql_tools import (
    direct_average_trip_distance_two_passengers,
    direct_count_more_than_five_passengers,
    direct_count_rows,
    direct_highest_average_fare_hour,
    direct_zero_passenger_column_name,
    setup_database,
)
from utils import closest_option, collect_tools

MODEL = "openai:gpt-4o-mini"


@pytest.fixture(scope="module")
def sql_agent():
    load_dotenv()
    setup_database()
    return create_sql_agent()


def test_setup_database_count():
    row_count = setup_database()
    assert row_count > 0
    print(f"Exact row count: {row_count}")
    print(f"Closest option: {closest_option(row_count, [1964624, 2964624, 3964624, 4964624])}")


@pytest.mark.asyncio
async def test_average_trip_distance_two_passengers(sql_agent):
    result = await sql_agent.run("What's the average trip distance for rides with 2 passengers?")
    capture_usage(MODEL, result)
    direct_value = direct_average_trip_distance_two_passengers()
    print(f"Direct average trip distance: {direct_value}")
    print(f"Agent result: {result.output.result_text}")
    assert result.output.result_text
    print(f"Closest option: {closest_option(direct_value, [2.78, 3.78, 4.78, 5.78])}")


@pytest.mark.asyncio
async def test_more_than_five_passengers(sql_agent):
    direct_count = direct_count_more_than_five_passengers()
    result = await sql_agent.run("How many trips had more than 5 passengers?")
    capture_usage(MODEL, result)
    assert result.output.sql_query
    assert str(direct_count) in result.output.result_text
    print(f"Direct count: {direct_count}")
    print(f"Closest option: {closest_option(direct_count, [2413, 12413, 22413, 32413])}")


@pytest.mark.asyncio
async def test_tool_call_order(sql_agent):
    result = await sql_agent.run("What is the most common payment type?")
    capture_usage(MODEL, result)
    tool_calls = collect_tools(result.all_messages())
    assert tool_calls
    assert tool_calls[0].name == "get_schema"
    assert any(tool.name == "run_sql" for tool in tool_calls)
    print(f"Second tool call: {tool_calls[1].name}")


@pytest.mark.asyncio
async def test_highest_average_fare_hour_with_judge(sql_agent):
    result = await sql_agent.run("Which hour of the day has the highest average fare amount?")
    capture_usage(MODEL, result)
    await assert_criteria(
        result,
        [
            "the SQL query correctly calculates average fare by hour of day",
            "the result identifies a specific hour as having the highest average fare",
            "the result includes the actual average fare amount",
        ],
    )
    direct_hour, direct_average = direct_highest_average_fare_hour()
    print(f"Correct hour: {direct_hour}, average fare: {direct_average}")
    print(f"Closest option: {closest_option(direct_hour, [4, 5, 17, 22])}")


@pytest.mark.asyncio
async def test_zero_passengers_column(sql_agent):
    result = await sql_agent.run("How many trips had zero passengers recorded?")
    capture_usage(MODEL, result)
    assert direct_zero_passenger_column_name() in result.output.sql_query
    print(f"Selected answer: {direct_zero_passenger_column_name()}")


@pytest.mark.asyncio
async def test_average_tip_amount_for_credit_card_payments(sql_agent):
    result = await sql_agent.run("What is the average tip amount for credit card payments?")
    capture_usage(MODEL, result)
    query = result.output.sql_query.lower()
    assert result.output.sql_query
    assert "tip_amount" in query
    assert "payment_type" in query


@pytest.mark.asyncio
async def test_pickup_location_with_most_trips(sql_agent):
    result = await sql_agent.run("Which pickup location had the most trips?")
    capture_usage(MODEL, result)
    query = result.output.sql_query.lower()
    assert result.output.sql_query
    assert "pulocationid" in query


@pytest.mark.asyncio
async def test_average_fare_for_trips_longer_than_10_miles(sql_agent):
    result = await sql_agent.run("What is the average fare amount for trips longer than 10 miles?")
    capture_usage(MODEL, result)
    query = result.output.sql_query.lower()
    assert result.output.sql_query
    assert "fare_amount" in query
    assert "trip_distance" in query


@pytest.mark.asyncio
async def test_busiest_day_of_week(sql_agent):
    result = await sql_agent.run("What was the busiest day of week?")
    capture_usage(MODEL, result)
    query = result.output.sql_query.lower()
    assert result.output.sql_query
    assert "tpep_pickup_datetime" in query
