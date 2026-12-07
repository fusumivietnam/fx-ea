# Risk and observation state acceptance — pending MT5 execution
Refs #1 #5 #11. No execution route is permitted.
- Demo terminal: explicit unique state scope per account and EA instance; single writer. Observe a closed bar, restart, verify previously checkpointed symbol events are suppressed. Portfolio alignment checkpoint is session-local.
- Empty scope means no persistence; tester never reads/writes terminal globals. Invalid/corrupt checkpoint or write failure stops observation. Reset only by operator when EA stopped; terminal globals expire after inactivity and are not a durable trade ledger.
- Validate buy/sell stop geometry, reject nonfinite prices, missing identifiers and invalid side.
- Sizing: compare account-currency loss to supplied synthetic budget across broker symbols and volume steps. Reject below-minimum, invalid contract metadata and failed profit calculation. Commission, spread changes, slippage and aggregate exposure are not covered by this estimate.
- Test that RiskGate still returns false even for a valid intent. No OrderSend path. Compile and runtime evidence required.
- Future: durable transaction reconciliation, portfolio risk, approved limits, margin, locks and idempotent execution.

## Namespace and lock increment
New FX2 keys deliberately do not migrate old FXOBS1 checkpoints. Validate length <=63, ASCII, unique account/server/scope/symbol/timeframe. Overlength or unsupported characters reject initialization; no truncation. One observer per demo terminal using exclusive file handle; verify a second chart cannot start, failed initialization releases handle, and restart reacquires it. Verify account change stops observation, tester bypasses terminal lock, separate terminal directories are independent. Run Scripts/FxCoreTests.mq5 and capture FXTEST SUMMARY and return code. Owner-supplied MT5 Experts screenshot reviewed, terminal-displayed 2026-12-07 22:42:14.705, FxCoreTests (EURUSD,M5): all ten named checks PASS; FXTEST SUMMARY checks=10 failures=0. Runtime output observed, exact installed EX5 hash, revision and script return code not supplied; build manifest for this run not yet linked. No trade permission inferred beyond tested FxMaySubmitOrders false.

Second-instance rejection observed in owner screenshot; lock release/reacquisition and checkpoint restart still pending.

Owner screenshot 2026-12-07: two FX2 global variables with identical value 1796659200 displayed at 22:54, demo observer initialized again at 22:54:36; both symbols logged bar 16:00 again after earlier session at 22:51–22:52. Checkpoint creation observed; earlier scope and full key names not established. Same-scope restart deduplication remains inconclusive. Repeat with unchanged scope/account/symbol/timeframe within same closed bar; capture FXOBS and FXSYNC after restart. No raw screenshot or account identifiers published.
