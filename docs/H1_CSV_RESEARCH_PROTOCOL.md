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

## Windows private research workflow (no trades)
Use Python installed on the Windows host. The optional official MetaTrader5 Python bridge must be installed in that Python environment and connected to an authorized **read-only data** session; script imports `MetaTrader5` only for `initialize`, `copy_rates_range` and `shutdown`, never `order_send`. Check terminal's history availability and Max. bars in chart first. Keep any export and CLI outputs **outside** the Public Git checkout.

Example commands for an intentionally historical interval (UTC); replace symbol, broker declaration and costs based on verified data:

```bat
mkdir "C:\FX-EA\FX-EA-Private-Receipts\h1-research"
"C:\Python314\python.exe" "C:\FX-EA\evidence-agent\research\python\mt5_h1_export.py" --symbol EURUSD --from-utc 2025-01-01T00:00:00Z --to-utc 2025-07-01T00:00:00Z --asof-utc 2025-07-02T00:00:00Z --output "C:\FX-EA\FX-EA-Private-Receipts\h1-research\EURUSD_H1_private.csv"
"C:\Python314\python.exe" "C:\FX-EA\evidence-agent\research\python\run_h1_research.py" --csv "C:\FX-EA\FX-EA-Private-Receipts\h1-research\EURUSD_H1_private.csv" --asof-utc 2025-07-02T00:00:00Z --broker "DECLARED_BROKER" --symbol EURUSD --capture-method "MT5_Python_copy_rates_range" --roundtrip-cost-price "REPLACE_WITH_VERIFIED_PRICE_UNIT_COST"
```

The example cost placeholder is deliberately invalid until replaced. **Do not assume price-unit cost equals spread points, pip value, a commission percentage or account currency.** Some installations lack the official Python bridge; a private UTF-8 CSV with the exact schema can instead be exported using a separately reviewed local method. No automated download or import of third-party licensed data and no upload to GitHub. The CSV exporter refuses to overwrite existing files and refuses outputs under the Public repository. The research CLI prints only aggregated price-unit observations to console, not source metadata or private file content.

**Outstanding before interpreting results:** verify broker/server and timezone, file fingerprint privately, data availability and missing-hour count, close-bar capture cutoff, cost assumptions, bid/ask side and ticks, date partitions, account currency conversion, capital/risk model, OOS/walk-forward and MT5 Strategy Tester parity. The absence of order submission is intentional, not a data defect. The script's `asof_utc` is a declared snapshot cutoff and **not** cryptographic proof of capture time.

## R-001 fixed cost sensitivity and chronological holdout — 2026-12-28
Owner private MT5 H1 CSV produced a first owner-reported baseline with 3068 H1 bars, 3047 conceptual trades, gross_total_price +0.0539000000000012, net_total_price -0.5554999999999988 at fixed price-unit cost 0.00020, expectancy_price -0.000182310469314079..., PF 0.6635494773, provenance DECLARED_UNVERIFIED and release INCONCLUSIVE. This is *not* risk-adjusted account profit or an authentic broker fill study. Cost-free average gross = about +0.177 pip per conceptual trade, too small to support trading after modeled 2-pip expense. This is source evidence from owner-supplied aggregate, not our access to their private raw CSV.

**Pre-register before new evaluation:** cost grid of nonnegative price-unit amounts 0, 0.00005, 0.00010, 0.00020, 0.00030 (0, 0.5, 1, 2 and 3 conventional EURUSD pips at 0.0001/pip); report net profit factor, expectancy, net total and trade count for each without choosing the best row as a future policy. Classify those as *hypothetical costs*, not observed bid/ask, fee or slippage.

**Chronological diagnostic, not untouched OOS:** fixed 70/30 partition by observation timestamp, with first 70% of already created trades labeled `DEVELOPMENT` and last 30% `HOLDOUT_DIAGNOSTIC`; never shuffle or use the holdout to select a cost, strategy rule or model. Because the complete January–July 2025 sample has already been seen by the owner, the second portion is **NOT independent locked OOS**. The true next OOS must be from later unseen chronological market data; pre-register before retrieval and do not tune on it.

**Shared signal contracts:** compute signal once with original `simulate(bars, Decimal(0))`, then derive each scenario's net result from that immutable pre-cost observation sequence to guarantee identical trades/signals and avoid recomputing any signal on future data. Output fixed redacted aggregate cost rows; include declaration-only provenance and explicit non-order/no-release flags. PF is undefined when gross loss absent; no account-currency PnL or drawdown. Do not expose symbol, broker, timestamps, original quote, paths, accounts or raw fills. No change to Execution Gate or risk policy.

**Tests:** fixed cost grid, arithmetic identity `net = gross - N × cost`, time-order partition, positive/negative/flat/PF edge, small sample, invalid metadata/data, input secrecy and CLI redaction. Windows owner-run results and real-time heldout evidence separate from synthetic CI.
