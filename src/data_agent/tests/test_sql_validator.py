import pytest

from data_agent.utils.sql_validator import validate_sql


def test_adds_default_limit():
    assert validate_sql("SELECT id FROM orders").endswith("LIMIT 10")


def test_keeps_allowed_limit():
    assert validate_sql(
        "SELECT id FROM orders LIMIT 1000"
    ).endswith("LIMIT 1000")


@pytest.mark.parametrize("query", [
    "SELECT id FROM orders LIMIT 1001",
    "SELECT 1; SELECT 2",
    "DELETE FROM orders",
])
def test_rejects_queries_outside_policy(query):
    with pytest.raises(ValueError):
        validate_sql(query)