# V0.1 technical gap register
Audit baseline: 7cc1c8c6, PR #10, issue #12, 2026-12-07. Static findings are not runtime evidence.
| ID | Priority | Finding | Disposition |
|---|---|---|---|
| BUG-001 | P0 | CI checkout failed before tests; 64-character revision treated as branch/tag pattern in run 47673259928 | Branch/ref checkout plus exact revision check proposed; CI evidence pending |
| BUG-002 | P1 | TimeCurrent can freeze without ticks | Live connection/estimated server clock guard added; clock skew tests pending |
| BUG-003 | P1 | Pre-copy synchronization check can prevent history request | CopyRates before synchronization gate; cold-start test pending |
| BUG-004 | P1 | Checkpoint account/broker namespace not automatic | Open; require unique scope, no trading |
| BUG-005 | P1 | Concurrent writers unsupported, checkpoint before log may lose event on crash | Open; define ownership and durable ledger |
| BUG-006 | P1 | Broker metadata retrieval and finite checks incomplete | Explicit success and finite checks added; volume grid, costs and broker tests pending |
| BUG-007 | P1 | Regressed bar admitted to alignment | Excluded before alignment; regression tests pending |
| BUG-008 | P2 | Per-timer array allocation | Allocate once in OnInit; performance evidence pending |
| GAP-002 | P0 | No MetaEditor compile evidence | Open |
| GAP-003 | P0 | No portfolio risk, drawdown, margin, currency exposure | Open; order route disabled |
| GAP-005 | P0 | No execution/reconciliation | Open; order route disabled |
| GAP-006 | P1 | No replay, bounded scan or session-aware gap classification | Open |
| GAP-008 | P1 | No MQL5 executable tests | Open |
| GAP-010 | P1 | Branch protection not verified | Owner action |
No gap closed without evidence. Do not call V0.1 accepted.
