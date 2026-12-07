# Source traceability
Checked 2026-12-07. Original implementation only; no external code copied.
| ID | Primary source | Design decision | Evidence required |
|---|---|---|---|
| SRC-01 | https://www.mql5.com/en/docs/dateandtime/timecurrent | Last quote clock is not wall clock | Quiet market/stale data |
| SRC-02 | https://www.mql5.com/en/docs/dateandtime/timetradeserver | Estimated server time in demo; tester simulated time; local clock dependency | Clock skew/disconnect |
| SRC-03 | https://www.mql5.com/en/docs/series/copyrates | Request history, verify count, then synchronization; shift 1 | Cold start, delayed history |
| SRC-04 | https://www.mql5.com/en/docs/globals | Shared terminal scope, four-week inactivity expiry | Restart, collision, expiry |
| SRC-05 | https://www.mql5.com/en/docs/trading/ordercalcprofit | Account-currency estimate, not realized loss | Broker matrix |
| SRC-06 | https://www.mql5.com/en/docs/constants/environment_state/marketinfoconstants | Explicit broker metadata and volume constraints | Invalid metadata, grid boundaries |
| SRC-07 | https://www.mql5.com/en/docs/event_handlers/ontimer | Event handling and queue behavior; prior research register | Workload test |
For each change record source, requirement, original design, code path, fixture, observed result and limitation. Community articles are leads, not API authority or profitability proof. See knowledge/MQL5_COMMUNITY.md.
