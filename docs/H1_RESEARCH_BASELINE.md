# H1 research baseline R-001 — synthetic-only, no execution (Issue #16)

**Status:** research specification, not a validated strategy. Hypothesis under evaluation: previous two completed H1 closes have directional information about the next bar's *open-to-next-open* movement. It may have no edge.

**Source-derived:** MQL5 `CopyRates` positions are relative to current bar: position 0 is forming, position 1 is most recently closed (https://www.mql5.com/en/docs/series/copyrates). Native Strategy Tester, not this reference, is needed for broker-realistic fills and live-like event tests (https://www.mql5.com/en/docs/runtime/testing). This baseline never calls a broker, terminal, indicator, MQL5 strategy or order API.

**Synthetic model:** input is a chronological tuple of completed OHLC H1 bars, with integer epoch-second bar start and finite positive `Decimal` prices. Each bar has high >= max(open, close), low <= min(open,close). Bar times strictly increase; allow weekend/gap multiples of 3,600 seconds, reject intrabar/non-H1 alignment and duplicates. No numeric float coercion.

**At decision `i`:** only use `bars[i-2].close` and `bars[i-1].close`. If most recently closed price is higher, position +1, lower -1, equal 0/no trade. Hypothetically enter at `bars[i].open` and exit at `bars[i+1].open`, so a fully known next open is required for *measurement*; never consult it in signal construction. One-bar holding; positions are conceptual independent research observations, no account size/lot, SL/TP, margin, risk approvals, simultaneous orders or live routing.

**Cost:** user-supplied nonnegative finite `Decimal` `roundtrip_cost_price` is subtracted once per nonzero observation in *price units*; must not be confused with pips, account-currency PnL or actual broker commissions. No presumed realistic default. Fees/slippage/spreads and contract conversions cannot be accurately represented without broker data; all are out of scope.

**Metrics:** count of nonflat observations, sum of gross and net directional open-to-open price changes, net arithmetic expectancy per observation, number positive/negative/zero net outcomes, gross profit over gross loss magnitude **computed on net-per-observation results**; profit factor is `None` when there is no negative observation or no trades. Never interpret a positive synthetic result as profitability or an edge. No guarantee on stop fills.

**Acceptance fixtures:** rising/falling/flat prior closes; short history; deterministic costs reducing PnL; malformed timestamps/duplication/off-hour time; invalid OHLC/non-finite/float/negative cost; no-lookahead (change current/next bar close and high/low without changing previous closes must not affect sign); exact arithmetic and PF undefined. Only `unittest` synthetic fixtures in public CI. No historical dataset, OOS, live/demo execution or performance claim in this increment.

**Future gate:** broker-authentic H1 data provenance and coverage; costs converted to account currency with contract specs; validated event timing; independent portfolio risk plus Execution Gate; chronological OOS/walk-forward; native MT5 tester and owner authorization. The reference does not grant `order_authorized`.
