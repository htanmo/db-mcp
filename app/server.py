import json
from typing import Any

from mcp.server.fastmcp import FastMCP
from sqlalchemy import inspect, text
from app.config import ALLOWED_SCHEMAS, MAX_ROWS, QUERY_TIMEOUT_MS
from app.db import engine
from app.security import validate_readonly_sql

mcp = FastMCP("postgres-database-manager")

def _check_schema(schema: str) -> None:
    if schema not in ALLOWED_SCHEMAS:
        raise ValueError(f"Schema '{schema}' is not allowed. Allowed: {sorted(ALLOWED_SCHEMAS)}")

@mcp.tool()
def list_tables(schema: str = "public") -> dict[str, Any]:
    """List tables and views in an allowed PostgreSQL schema."""
    _check_schema(schema)
    inspector = inspect(engine)
    return {
        "schema": schema,
        "tables": inspector.get_table_names(schema=schema),
        "views": inspector.get_view_names(schema=schema),
    }

@mcp.tool()
def describe_table(table_name: str, schema: str = "public") -> dict[str, Any]:
    """Describe a table's columns, types, nullability, defaults, and primary key."""
    _check_schema(schema)
    inspector = inspect(engine)
    if table_name not in set(inspector.get_table_names(schema=schema)):
        raise ValueError(f"Table '{table_name}' was not found in schema '{schema}'.")
    columns = inspector.get_columns(table_name, schema=schema)
    pk = inspector.get_pk_constraint(table_name, schema=schema)
    return {
        "schema": schema,
        "table": table_name,
        "columns": [
            {
                "name": c["name"],
                "type": str(c["type"]),
                "nullable": c["nullable"],
                "default": str(c["default"]) if c["default"] is not None else None,
            }
            for c in columns
        ],
        "primary_key": pk.get("constrained_columns", []),
    }

@mcp.tool()
def run_readonly_query(query: str) -> dict[str, Any]:
    """Execute one bounded, read-only SELECT/CTE query and return JSON rows."""
    safe_query = validate_readonly_sql(query)
    try:
        with engine.connect() as connection:
            with connection.begin():
                connection.exec_driver_sql("SET TRANSACTION READ ONLY")
                connection.exec_driver_sql(f"SET LOCAL statement_timeout = {int(QUERY_TIMEOUT_MS)}")
                result = connection.execute(
                    text(f"SELECT * FROM ({safe_query}) AS mcp_result LIMIT {MAX_ROWS + 1}")
                )
                rows = [dict(row._mapping) for row in result]
        truncated = len(rows) > MAX_ROWS
        rows = rows[:MAX_ROWS]
        safe_rows = json.loads(json.dumps(rows, default=str))
        return {
            "rows": safe_rows,
            "row_count": len(safe_rows),
            "truncated": truncated,
            "max_rows": MAX_ROWS,
        }
    except Exception as exc:
        raise RuntimeError(f"Database query failed: {exc}") from exc

if __name__ == "__main__":
    mcp.run(transport="stdio")
