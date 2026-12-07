# Coding standard
Read official API and relevant Algo Book chapter before implementing. Record source and acceptance fixture in SOURCE_TRACEABILITY; distinguish documented facts from design assumptions.
- Explicit types and units; check return values, finite numbers, invalid enum and missing data. Reject rather than silently coerce.
- Closed bars only; distinguish broker time, simulated time and elapsed monotonic time.
- One central risk approval route; no direct order submission by strategies. No live route in V0.1.
- Bound resource usage, document blocking API behavior, isolate tester state; no secrets or account-specific values in public logs.
- Test normal, boundary, invalid, failure and restart paths. Python reference tests do not certify MQL5 parity.
- Review external license and provenance before import; no copied third-party code without authorization.
- Document limitations and actual evidence, not hypothetical test success.
