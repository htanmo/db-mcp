# Database Management MCP Server

A Python MCP server for inspecting PostgreSQL and running bounded, read-only SQL queries.

## Features
- List tables and views in an allowed schema
- Describe table columns and primary keys
- Run one bounded SELECT/CTE query
- Read-only PostgreSQL transaction and statement timeout
- Environment-based credentials
- SQL validation tests

This starter intentionally does not expose INSERT, UPDATE, DELETE, DDL, or arbitrary write access.

## Windows setup

Requires Python 3.10+ and a running PostgreSQL instance.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env`:

```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/mcp_backend
MAX_ROWS=100
QUERY_TIMEOUT_MS=5000
ALLOWED_SCHEMAS=public
```

Create the database if needed:

```sql
CREATE DATABASE mcp_backend;
```

Run tests:

```powershell
python -m pytest
```

Run the MCP server:

```powershell
python -m app.server
```

The server uses stdio. It may appear to wait silently; that is normal. stdout is reserved for MCP protocol messages.

## MCP client configuration

Add a server entry to your MCP host's configuration, replacing the project path:

```json
{
  "mcpServers": {
    "postgres-database-manager": {
      "command": "C:\\path\\to\\database-management-mcp\\.venv\\Scripts\\python.exe",
      "args": ["-m", "app.server"],
      "env": {
        "DATABASE_URL": "postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/mcp_backend",
        "MAX_ROWS": "100",
        "QUERY_TIMEOUT_MS": "5000",
        "ALLOWED_SCHEMAS": "public"
      }
    }
  }
}
```

Keep credentials private. Use your MCP host's secure secret mechanism where available, and restart the host after changing its configuration.

## MCP tools
- `list_tables(schema="public")`
- `describe_table(table_name, schema="public")`
- `run_readonly_query(query)`

The query tool returns at most MAX_ROWS records. Use this for trusted local development, not as a publicly exposed database endpoint.

## Production hardening
Use a dedicated PostgreSQL role with SELECT-only grants, schema/table allowlists, authentication for remote transports, audit logging, and integration tests. Do not rely on SQL string validation as the only security boundary.
