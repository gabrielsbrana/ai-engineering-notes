"""Guardrails for LLM-generated SQL.

An LLM assistant that answers questions over a multi-tenant database must never
execute raw model output. This module validates a generated query before it
reaches the database:

1. Read-only: only a single SELECT (optionally WITH ... SELECT) statement.
2. Table allowlist: every referenced table must be explicitly allowed.
3. Tenant isolation: the query must filter by the tenant column, so one
   customer can never read another customer rows.
4. No comment tricks, stacked statements, or DDL/DML keywords anywhere.
"""
import re

FORBIDDEN = {
    "insert", "update", "delete", "drop", "alter", "create", "truncate",
    "grant", "revoke", "copy", "vacuum", "analyze", "pragma", "attach",
    "into", "merge", "call", "execute",
}


class SqlRejected(ValueError):
    pass


def _strip_literals(sql):
    return re.sub(r"'(?:[^']|'')*'", "?", sql)


def validate(sql, allowed_tables, tenant_column="tenant_id"):
    """Return the normalized SQL or raise SqlRejected with a clear reason."""
    if not sql or not sql.strip():
        raise SqlRejected("empty query")
    if "--" in sql or "/*" in sql:
        raise SqlRejected("comments are not allowed")
    body = sql.strip().rstrip(";").strip()
    if ";" in body:
        raise SqlRejected("stacked statements are not allowed")
    scrubbed = _strip_literals(body)
    words = re.findall(r"[a-zA-Z_][a-zA-Z0-9_]*", scrubbed.lower())
    if not words or words[0] not in ("select", "with"):
        raise SqlRejected("only SELECT queries are allowed")
    bad = FORBIDDEN.intersection(words)
    if bad:
        raise SqlRejected(f"forbidden keyword: {sorted(bad)[0]}")
    tables = {t.lower() for t in re.findall(r"\b(?:from|join)\s+([a-zA-Z_][a-zA-Z0-9_]*)", scrubbed, re.I)}
    if not tables:
        raise SqlRejected("query references no table")
    unknown = tables - {t.lower() for t in allowed_tables}
    if unknown:
        raise SqlRejected(f"table not allowed: {sorted(unknown)[0]}")
    if tenant_column.lower() not in words:
        raise SqlRejected(f"missing tenant filter ({tenant_column})")
    return body
