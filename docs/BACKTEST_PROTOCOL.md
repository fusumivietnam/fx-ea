# Backtest protocol
1. Register hypothesis, version/commit, private preset identifier, data source, symbols, time zone, dates, costs and acceptance criteria before testing.
2. Use MT5 multi-symbol tester, real ticks where available; verify history coverage, gaps, synchronization, broker contract specs, spreads, commissions, swaps and account mode.
3. Split chronologically into development, validation and locked out-of-sample; avoid future leakage and repeated OOS tuning. Use walk-forward where justified.
4. Compare a baseline and ablation variants; measure net expectancy, profit factor, equity drawdown, recovery, exposure, trade count and risk-adjusted returns. Specify metric definitions and sampling.
5. Stress costs, slippage, parameter neighborhoods and clustered losses; Monte Carlo must preserve relevant dependence. Record failed trials too.
6. Forward-test demo and compare expected vs actual fills, state, risk and logs; require owner review before any live decision.

Experiment manifest: ID, hypothesis, commit, compiler/build, data fingerprint, preset hash, dates, costs, metrics, artifacts, limitations, decision. Store sensitive reports privately. No fabricated results; public summaries must be redacted.
