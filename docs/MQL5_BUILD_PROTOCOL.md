# Reproducible MQL5 build and test protocol (#13)
## Source basis
- https://www.metatrader5.com/en/metaeditor/help/beginning/integration_ide : command-line compilation and log.
- https://www.metatrader5.com/en/metaeditor/help/development/compile : compiler output and executable.
- https://www.mql5.com/en/docs/event_handlers/onstart : script result.
- https://www.mql5.com/en/articles/9266 : community lead for batch compilation; no code copied.
## Local Windows build
Install official MT5/MetaEditor from a trusted distribution. Use an isolated machine or VM without live accounts. Close existing MetaEditor instances. Use an English compiler interface/log. Obtain a clean checkout of the exact PR head; Git client must support the repository object format. Run from repo root:
```powershell
.\tools\build-mql5.ps1 -MetaEditor "C:\Program Files\MetaTrader 5\metaeditor64.exe" -ExpectedCommit "<full revision>"
```
The script stages committed sources in a new directory, compiles Experts/ForexBots and Scripts/FxCoreTests, requires recognizable zero-error/zero-warning log and nonempty fresh EX5, and records revision, compiler version/hash and artifact hashes. Exit code alone is not accepted. The /inc switch and log conventions worked on owner-reported MetaEditor build 6380; if log location, language or flags differ, fail and inspect, do not waive the gate. Manual fallback: copy only the staged project files into an isolated terminal MQL5 tree, compile both with F7 and save logs with revision and hashes.
## Native runtime (separate)
In an isolated demo terminal, install the exact compiled outputs, execute FxCoreTests on a chart and capture FXTEST lines, summary and script result code; run CORE_SMOKE and RISK_STATE_SMOKE. Verify no order submission. No live credentials. Keep raw logs private; redact paths, IDs and server information before public evidence. Record pass/fail per test with build, revision and artifact hash. Never treat compile success as runtime success.
## CI security
Do not attach a persistent self-hosted runner with access to a trading terminal or private data to a public repository. Prefer isolated disposable Windows build environment, manual approved builds initially. No untrusted PR execution on privileged systems.

Owner-supplied manifest reviewed: revision 94cc62189a0bd5f827d2531d7c2005a6907e49897e51d6cc0c1af0ad8045b936, UTC 2026-12-07T15:22:58Z, MetaEditor 5.0.0.6380; ForexBots 0 errors/0 warnings (567 ms), FxCoreTests 0 errors/0 warnings (404 ms); both exit codes 1, both EX5 and log hashes reported. Native tests not_run. Hashes not independently recomputed from binaries. Raw manifest retained privately.
Build manifest summary should be plain text; serialization correction pending Windows verification.

Installed artifact verifier and synthetic acceptance fixtures: see [EX5 verification](EX5_VERIFICATION.md) (#14). Synthetic Windows tests 9/9 passed at e807bbc; actual artifact verification pending; hash verification does not establish loaded runtime identity.
