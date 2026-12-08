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

| SRC-08 | https://www.mql5.com/en/docs/account/accountinfointeger and https://www.mql5.com/en/docs/account/accountinfostring | Local account/server namespace, no identity logging | Account switch and namespace tests |
| SRC-09 | https://www.mql5.com/en/book/common/files/files_open_close and https://www.mql5.com/en/docs/files/fileopen | Exclusive file handle without sharing flags; one observer per terminal | Second instance, release and restart |
| SRC-10 | https://www.mql5.com/en/docs/event_handlers/onstart | Native script return code and log evidence | Compile/run FxCoreTests |

## Build infrastructure (#13)
- https://www.metatrader5.com/en/metaeditor/help/beginning/integration_ide — command-line compile and log; require actual compiler evidence.
- https://www.metatrader5.com/en/metaeditor/help/development/compile — executable generation and error handling.
- https://www.mql5.com/en/book/intro/edit_compile_run — MQ5 to EX5 and manual F7 fallback.
- https://www.mql5.com/en/articles/9266 — community batch compilation lead, no code reused.
- Independent design: stage committed files, validate exact revision and fresh EX5, hash artifacts; /inc compatibility and PowerShell runtime pending.

## Central risk reference (#5)
- https://www.mql5.com/en/docs/constants/environment_state/accountinformation — equity and margin amounts in account currency; margin level in percent. Verified 2026-12-07.
- https://www.mql5.com/en/docs/trading/ordercalcprofit — estimated P/L in account currency; failure and market dependence. Verified 2026-12-07.
- Independent Python Decimal model in research/python/central_risk.py; synthetic tests in tests/test_central_risk.py. Not a broker adapter or trading permission. Persistence, account snapshot completeness, cash-flow reconciliation and margin/exposure checks remain separate requirements.

- https://www.mql5.com/en/docs/constants/errorswarnings/warningscompile and https://www.mql5.com/en/book/basis/preprocessor/preprocessor_properties — warning 68 and version format; normalize property to 0.100 and verify with installed compiler. No release/version scope change.

- Warning 68 follow-up (#13): https://www.mql5.com/en/forum/393733/page1004 (MetaQuotes administrator post 10036: major >=1); https://www.mql5.com/en/articles/385 (1.00 example). Prior 0.100 fix failed on owner compiler. Use 1.00 metadata only; verify actual compile.

## Confirmed pivot research (#3)
- https://www.mql5.com/en/code/30 — central extreme with two neighbors each side; original generic strict L/R implementation, no copied code.
- https://www.mql5.com/en/docs/series — index zero unfinished; closed input contract and separate confirmation timestamp.
- https://www.mql5.com/en/book/applications/indicators_use/indicators_copybuffer — future adapter research; no MQL5 changes.
- Fixture: research/python/tests/test_market_structure.py; prefix invariance and validation. See MARKET_STRUCTURE_RESEARCH.md; execution evidence pending.

## Structure classification (#3)
- Python Decimal reference: https://docs.python.org/3/library/decimal.html — exact decimal representation and finite validation; classification rules are original design, not MetaQuotes strategy rules.
- Implementation and fixtures: research/python/market_structure.py and tests/test_market_structure.py. Isolated 19/19 PASS; see MARKET_STRUCTURE_RESEARCH.md for hashes and limitations.

## Causal close-break reference (#3)
Existing source basis: MqlRates OHLC and closed-bar contract linked in MARKET_STRUCTURE_RESEARCH.md. Strict close, consume/replace and activation ordering are original design, not external strategy rules. Python module/test blob identity checked; 29/29 isolated tests passed, full CI pending.
