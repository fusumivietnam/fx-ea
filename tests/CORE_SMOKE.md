# V0.1 observation smoke tests — pending execution
Copy src/MQL5/Experts and Include contents into corresponding MT5 data folders. Compile ForexBots.mq5 in MetaEditor; record build and full log. Attach to a demo chart; set InpSymbols to two valid broker symbols. Confirm one FXOBS per closed bar per symbol per session, no orders, no duplicate symbols accepted, invalid symbol rejected, stale quotes skipped. Real account initialization must fail. Test restart: symbol checkpoints are opt-in via InpStateScope; with blank scope, same bar may be logged again. Portfolio alignment remains session-local. Strategy Tester multi-symbol run: verify timer and synchronization behavior. No trading or position reconciliation; preliminary sizing helper exists but is not integrated into order submission. Do not close #1 until remaining acceptance criteria are implemented and verified.

## Synchronization (#11)
Check FXSYNC emits once only when every symbol has a valid closed bar with identical opening time in the same scan. Delay one symbol, invalidate its quote, or introduce a session gap: no mixed-time portfolio event. FXGAP is diagnostic, not proof of missed data. FXSLOW reports scans lasting at least two seconds; benchmark 1/7/32 symbols. Latest-only policy does not replay missing bars. Timer calls are not hard-bounded; CopyRates may block. Portfolio alignment deduplication remains session-local; symbol checkpoints are opt-in. Run with market open and real ticks; attach evidence before acceptance.

## Regression tests (#12)
Cold start with missing history: request history and wait for synchronized data. Disconnect or freeze quote feed: suppress observations. Regress a symbol timestamp: no portfolio alignment. Test clock skew, session gaps and tester time separately. Verify reused scan arrays reset each cycle. All MT5 cases pending execution.

Build both programs using docs/MQL5_BUILD_PROTOCOL.md before runtime tests; record exact revision and compiler evidence (#13).
