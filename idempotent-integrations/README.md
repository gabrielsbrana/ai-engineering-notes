# Idempotent Integrations

Patterns from production ERP/third-party integrations (Oracle, Winthor,
Sankhya, FOCCO) where retries and duplicates are a fact of life:

- **HMAC verification** before trusting any payload
- **Dedupe by event id** with TTL, so a retried webhook is processed once
- **Exponential backoff with jitter** for outbound calls, capped

```bash
python3 -m unittest discover -s tests
```

Production notes: the dedupe store here is in-memory for clarity; the same
`claim()` contract maps to a unique constraint in Postgres or `SET NX` in
Redis. Claim before processing, and make the downstream write itself
idempotent (upsert by external id) so a crash mid-flight is still safe.
