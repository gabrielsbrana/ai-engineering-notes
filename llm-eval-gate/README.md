# LLM Eval Gate

A minimal regression gate for LLM features, from running multi-agent
Text-to-SQL and WhatsApp automation in production:

- golden dataset of cases with `contains` / `exact` expectations
- candidate vs baseline pass-rate comparison
- explicit `ship` / `hold:below-floor` / `rollback:regression` decision

```bash
python3 -m unittest discover -s tests
```

Production notes: grow the dataset from real failures (every production miss
becomes a case), run the gate in CI on prompt/model changes, and keep a
feature flag so rollback is a config change, not a deploy.
