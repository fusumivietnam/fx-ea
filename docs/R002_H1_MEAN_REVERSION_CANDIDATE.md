# R-002 — candidate H1 mean-reversion research hypothesis (pre-registration only)

Status: proposed hypothesis **not implemented**, **not tested**, and **not selected for trading**. Linked #16/#4.

## Why a new hypothesis is warranted
Owner-observed R-001 on historical EURUSD H1 Jan–Jul 2025: gross per-trade price advantage about 0.177 pip but net negative at predeclared 0.5–3.0 pip cost proxies. Do not retune or optimize R-001 on these viewed observations. R-002 should test a distinct mechanism, not another threshold selected from R-001 performance.

## R-002 research question (independent engineering assumption, no edge assertion)
Hypothesis: on H1, a price excursion relative to a past-only rolling reference can mean-revert over subsequent bars, but may instead exhibit trend persistence or fail due to transaction costs. Suggested *candidate rule to specify separately before data exposure*: use completed H1 closes only; measure distance of most recently closed close to median of previous 20 fully closed closes (including that close); normalize by past-only rolling range (e.g. 20 high-low values). A signal against the excursion is an explicit testable conjecture, not permission to trade. Exact trigger and exit, trading hours, stop conditions, conflict priority, metadata, slippage, commission, data gaps and risk checks require owner-approved specification **before** running any unseen OOS. No discretionary threshold tuning after inspecting outcomes. No accidental lookahead into current bar's high/low, close or the next bar's price.

## Minimum acceptance before any implementation or demo
1. Verify broker symbol constraints and distinguish live spread snapshot from historical bid/ask and executed roundtrip transaction cost. Price-unit and account-currency conversion must be explicit. The read-only `broker_spread_probe.py` is insufficient for historical calibration on its own.
2. Register fixed signal/exit rules, timestamp decision convention, spread/commission/slippage stress grid and separate training/validation/untouched OOS *before* retrieval. Use new unseen data later than already-reviewed Jan–Jul 2025 sample, clearly state any overlapping market history.
3. Implement on a scoped follow-up Issue and branch with pure deterministic Python fixtures (positive, negative, stale and gap cases), independent MT5 tester parity and Central Risk/Execution Gate design; retain all order routes disabled.
4. Measure sample size, net expectancy, PF, drawdown proxy with explicitly named units, dependence and robust parameter neighborhoods; compare always-flat and R-001 benchmark without multiple-testing overclaim.
5. Any demo order-capable pathway requires separately approved central risk, risk-latch/restart reconciliation, actual broker execution tests and explicit owner approval. No live trading by default.

Official context: MQL5 [CopyRates](https://www.mql5.com/en/docs/series/copyrates) and [symbol_info](https://www.mql5.com/en/docs/python_metatrader5/mt5symbolinfo_py), [symbol_info_tick](https://www.mql5.com/en/docs/python_metatrader5/mt5symbolinfotick_py). Entry hypothesis is original research speculation, not asserted from sources or borrowed third-party strategy code.
