import pytest
from app.security import validate_readonly_sql

def test_accepts_select():
    assert validate_readonly_sql("SELECT 1") == "SELECT 1"

def test_accepts_cte():
    assert validate_readonly_sql("WITH x AS (SELECT 1) SELECT * FROM x").startswith("WITH")

@pytest.mark.parametrize("query", [
    "DELETE FROM users",
    "UPDATE users SET name = 'x'",
    "SELECT 1; DROP TABLE users",
    "SELECT pg_sleep(10)",
    "SELECT * FROM users -- comment",
    "SELECT nextval('seq')",
])
def test_rejects_unsafe_queries(query):
    with pytest.raises(ValueError):
        validate_readonly_sql(query)
