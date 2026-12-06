# Architecture
Proposed layout (not implemented):
```
src/MQL5/Experts/
src/MQL5/Include/{Core,Analysis,Strategies,Risk,Management,Interface}/
research/python/
tests/{unit,backtest,forward}/
presets/
knowledge/
docs/
```

Data feed → normalized closed-bar snapshots → regime/strategy adapters → signal intent → risk approval → execution → reconciliation → logging.

| Module | Contract |
|---|---|
| MarketData | Symbol metadata, synchronized timestamps, stale-data checks |
| Strategy | Signal intent only; no direct order submission |
| Risk | Size and approve/reject intent; aggregate exposures and limits |
| Execution | Normalize orders, check broker constraints, reconcile retcodes and fills |
| Management | Stops, basket lifecycle and optional position adjustments through risk gate |
| State | Persist identifiers, reconcile on restart; prevent duplicate orders |
| Monitoring | Structured logs, redacted dashboard and optional notifications |
| Python | Offline analysis, experiment manifests and metrics |

Handle MT5 hedging/netting explicitly; reject unsupported account modes. Separate live and tester adapters. Fail closed on missing data, invalid quotes, configuration or state. Do not add external services to critical execution path. No proprietary implementation in public tree.
