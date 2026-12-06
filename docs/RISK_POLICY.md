# Risk policy — public framework
All numeric budgets, account balances and broker-specific settings are restricted configuration, not published here. Owner must approve them before deployment.

- Default demo-only; enforce account mode and trading permissions.
- Size orders using equity, stop distance, tick value/size and volume constraints; round down; reject infeasible minimum volume or missing SL.
- Bound per-trade, basket, aggregate portfolio and currency exposure; include pending orders, costs and existing positions. Treat correlated positions conservatively.
- Enforce daily/weekly loss and peak-equity drawdown controls, persistent lock, explicit reset and audit trail. Define scope and reconcile after restart. Closing may fail; retry safely and alert. Thresholds are not guarantees.
- Spread, stale quotes, margin and slippage checks before orders; no unlimited retries or unbounded averaging.
- DCA and hedging disabled until separately validated; never assume hedging eliminates risk. Trailing and break-even cannot loosen protection.
- Stop-loss execution may slip or gap. Stress test adverse fills, liquidity and broker outages.
- Changes to risk limits require documented owner approval and test evidence. No live release without a validated private configuration.
