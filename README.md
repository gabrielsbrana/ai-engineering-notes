# AI Engineering Notes

Production-minded mini-projects by Gabriel Sbrana, based on systems I have shipped:
multi-tenant BI with Text-to-SQL (izbi), ERP integrations, and LLM automation.

Each project is small, dependency-free (Python standard library), and tested:

| Project | Problem it solves |
|---|---|
| [text-to-sql-guardrails](text-to-sql-guardrails/) | Validate LLM-generated SQL before execution: read-only, table allowlist, tenant isolation |
| [idempotent-integrations](idempotent-integrations/) | Webhook/API ingestion that survives retries and duplicates: HMAC signature, dedupe, backoff |
| [llm-eval-gate](llm-eval-gate/) | Regression gate for LLM features: golden dataset, scoring, ship/rollback decision |

Run all tests:

```bash
python3 -m unittest discover -s text-to-sql-guardrails/tests
python3 -m unittest discover -s idempotent-integrations/tests
python3 -m unittest discover -s llm-eval-gate/tests
```

No invented metrics: these are reference implementations of patterns used in production work, not benchmarks.
