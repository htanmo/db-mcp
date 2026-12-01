import re

BLOCKED_WORDS = {
    "insert", "update", "delete", "drop", "alter", "create", "truncate",
    "grant", "revoke", "copy", "call", "do", "execute", "prepare",
    "vacuum", "analyze", "refresh", "merge", "into", "set", "reset",
    "pg_sleep", "nextval", "setval", "lo_import", "lo_export",
}

def validate_readonly_sql(query: str) -> str:
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must be a non-empty string.")
    q = query.strip()
    if "--" in q or "/*" in q or "*/" in q:
        raise ValueError("SQL comments are not allowed.")
    if ";" in q.rstrip(";"):
        raise ValueError("Only one SQL statement is allowed.")
    q = q.rstrip(";").strip()
    if not re.match(r"^(SELECT|WITH)\b", q, flags=re.IGNORECASE):
        raise ValueError("Only SELECT queries and read-only CTEs are allowed.")
    scrubbed = re.sub(r"'(?:''|[^'])*'", "''", q)
    tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_]*", scrubbed.lower())
    found = sorted(set(tokens) & BLOCKED_WORDS)
    if found:
        raise ValueError(f"Query contains blocked SQL keyword(s): {', '.join(found)}")
    return q
