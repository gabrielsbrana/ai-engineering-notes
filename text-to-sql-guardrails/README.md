# Text-to-SQL Guardrails

Reference implementation of the validation layer between an LLM and a
multi-tenant database, based on the izbi BI platform (Text-to-SQL assistant
in production).

The model proposes SQL; this layer decides whether it may run:

- single read-only `SELECT` only, no stacked statements or comments
- table allowlist per tenant/workspace
- mandatory tenant filter, so cross-tenant reads are rejected before execution
- string literals are scrubbed before keyword checks, so `note = 'delete later'`
  is data, not a statement

```bash
python3 -m unittest discover -s tests
```

Trade-off: regex validation is a first gate, not a parser. In production this
pairs with a read-only database role, statement timeout, row limit, and an
AST-level check. Defense in depth, cheapest check first.
