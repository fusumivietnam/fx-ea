# MQL5 Community research register
Reviewed 2026-12-06. Links and original engineering notes only; no third-party code imported. Official documentation is authoritative for API behavior; articles and forum posts are research leads, not validated trading results.

| ID | Source | Finding / proposed application | Status |
|---|---|---|---|
| MQL-001 | [OnTimer](https://www.mql5.com/en/docs/event_handlers/ontimer) | Timer events can coalesce; keep handlers bounded and measure missed bars | Reviewed; test pending |
| MQL-002 | [Multicurrency testing](https://www.mql5.com/en/book/automation/tester/tester_multicurrency_sync) | Cross-symbol bar clocks may differ; require explicit alignment for portfolio signals | Reviewed; test pending |
| MQL-003 | [Yuriy Bykov, load testing and new bars, 2024-08-29](https://www.mql5.com/en/articles/14574) | Investigate shared bar-event snapshots and benchmark scaling | Reviewed; independent design pending |
| MQL-004 | [Ushana Kevin Iorkumbul, portfolio engine, 2026-08-21](https://www.mql5.com/en/articles/23629) | Central allocation and exposure control; compare with single-EA architecture | Reviewed; independent design pending |
| MQL-005 | [Trade functions](https://www.mql5.com/en/docs/trading) | Evaluate OrderCalcProfit, OrderCheck and result reconciliation | Discovery; API review pending |
| MQL-006 | [Multi-symbol EA](https://www.mql5.com/en/book/automation/experts/experts_multisymbol) | Evaluate event and data access patterns | Discovery |
| MQL-007 | [Multi-system EA](https://www.mql5.com/en/articles/770) | Compare separate and combined strategy tests | Discovery |
| MQL-008 | [Multi-currency development series](https://www.mql5.com/en/articles/19684) | Research end-to-end deployment and normalization | Discovery |

## Intake and reuse
1. Register URL, author, date, source type, exact version and relevance.
2. Separate documented behavior, author hypothesis, independent design and empirical result.
3. Review [site terms](https://www.mql5.com/en/about/terms) and item-level license/permissions before importing or redistributing any material. Free access is not permission. If unclear, link only and independently implement general ideas. Do not copy examples, article text or protected products.
4. For approved dependencies record version/hash, license, attribution, provenance, security review and tests in a third-party register before merge.
5. Use synthetic fixtures and locked evaluation; reject unverified performance claims.
6. Public contributions go through Issues/PR review. Never publish credentials, account data, proprietary settings or restricted material.

## Next engineering work
For #1, test per-symbol new-bar observations separately from aligned portfolio snapshots; detect delayed and skipped bars, document timeout behavior and benchmark timer workload. Prefer one centralized EA for initial H1 use; distributed agents only if justified by evidence. For #5, evaluate account-currency loss calculation, order preflight and transaction reconciliation. No trading route enabled yet.
