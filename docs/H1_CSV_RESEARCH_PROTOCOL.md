# R-001 H1 CSV ingestion & evaluation — offline specification (#16)

## External source contracts (not performance evidence)
- [MQL5 MqlRates structure](https://www.mql5.com/en/docs/constants/structures/mqlrates) defines time as the bar **opening** time and OHLC as per-bar fields.
- [MQL5 CopyRates](https://www.mql5.com/en/docs/series/copyrates): position zero is the still-forming bar; never include it as a closed observation.
- [MetaTrader5 Python copy_rates_range](https://www.mql5.com/en/docs/python_metatrader5/mt5copyratesrange_py) documents UTC timestamp handling and terminal history limits. A CSV export by itself does not authenticate the broker feed or guarantee complete ticks/bars; store capture method separately.
- [Backtest protocol](BACKTEST_PROTOCOL.md) controls chronological split, historical coverage, cost realism, OOS and owner approval.

## Read-only import design, no MT5 connection
Exact CSV header `time_utc,open,high,low,close`, UTF-8 with optional BOM. `time_utc` must be a strict literal `YYYY-MM-DDTHH:MM:SSZ` with minute and second 00, interpreted as UTC bar **open**, not end-of-bar and not broker-local time. Values are nonempty positive finite decimal numbers. Timestamp must be increasing and on a UTC hour boundary, no duplicate, no non-hour gaps, no malformed OHLC. Whole file bounded to 32 MiB, max 200,000 rows, input is a *private local* file; no commit or logging. CSV-only parsing is independent of MT5 installation.

Require explicit immutable `asof_utc` (time of historical snapshot/capture, UTC, at hour boundary). Fail closed if any included bar is not completely closed: last bar start + 3600 <= asof. This is a necessary closure check, not a real quote/completeness guarantee. Count skipped full hours (gaps; weekend and maintenance expected). Distinguish **declared provenance** (broker/server, symbol, method, date range) from authenticated provenance (UNVERIFIED). Reject absent declarations, do not invent broker/timezone metadata. Real-data snapshots and all reports stay outside Public repository; never print raw OHLC, private IDs, file paths or actual account metrics to public CI.

The existing baseline `simulate` is a **price-unit research proxy**, not account PnL or a broker fill simulator. Require explicit nonnegative finite Decimal `roundtrip_cost_price`; no presumed spread/commission or default cost. Report no account-currency returns, lot sizes, drawdown of equity, or validated profitability. Net expectancy, PF, trades and net price delta may be measured on actual supplied H1 CSV after data validity checks, but still need real spread/slippage, tick validation and locked OOS for decision-making.

## Test-first acceptance
Synthetic CSV tests for standard/UTF-8 BOM, timezone offsets/non-UTC formats, invalid/duplicate/regressing/intrahour timestamps, same-hour last bar open (forming), missing data, nonfinite/invalid OHLC, invalid manifest, oversize and max rows, gap count, and exact reference arithmetic. Result must always mark `data_provenance=DECLARED_UNVERIFIED`, `snapshot_completeness=UNVERIFIED`, `order_authorized=False` and `release_gate=INCONCLUSIVE`. No public real CSV.
