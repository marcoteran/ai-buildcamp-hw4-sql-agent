from dotenv import load_dotenv

from cost_tracker import display_total_usage, reset_cost_file


def pytest_sessionstart(session):
    load_dotenv()
    reset_cost_file()


def pytest_sessionfinish(session, exitstatus):
    display_total_usage()
