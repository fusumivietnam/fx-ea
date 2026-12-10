# V0.1 technical gap register
Audit baseline: 7cc1c8c6, PR #10, issue #12, 2026-12-07. Static findings are not runtime evidence.
| ID | Priority | Finding | Disposition |
|---|---|---|---|
| BUG-001 | P0 | CI checkout failed before tests; 64-character revision treated as branch/tag pattern in run 47673259928 | Run 47755586601 confirmed SHA-1 client vs SHA-256 server; explicit object-format initialization and exact fetch committed (8137c85c); CI runs 47755961164 and 47756013340 succeeded; first log verified 10 tests |
| BUG-002 | P1 | TimeCurrent can freeze without ticks | Live connection guard: disconnect/reconnect positive path supported by Experts and owner Journal confirmation; connected stale quote and clock skew pending |
| BUG-003 | P1 | Pre-copy synchronization check can prevent history request | CopyRates before synchronization gate; cold-start test pending |
| BUG-004 | P1 | Checkpoint account/broker namespace not automatic | Account/server length-prefixed namespace added; runtime isolation and key-length acceptance pending |
| BUG-005 | P1 | Concurrent writers unsupported, checkpoint before log may lose event on crash | Second-instance rejection and same-bar M1 EA restart deduplication observed; full process exit confirmation, crash recovery and durable event ledger remain open |
| BUG-006 | P1 | Broker metadata retrieval and finite checks incomplete | Explicit success and finite checks added; volume grid, costs and broker tests pending |
| BUG-007 | P1 | Regressed bar admitted to alignment | Excluded before alignment; regression tests pending |
| BUG-008 | P2 | Per-timer array allocation | Allocate once in OnInit; performance evidence pending |
| GAP-002 | P0 | Strict compiler gate | Met at 94cc621 and 27bcf34; owner manifest output reviewed; revalidate when MQL5 changes (#13) |
| GAP-003 | P0 | No portfolio risk, drawdown, margin, currency exposure | Open; order route disabled |
| GAP-005 | P0 | No execution/reconciliation | Open; order route disabled |
| GAP-006 | P1 | No replay, bounded scan or session-aware gap classification | Open |
| GAP-008 | P1 | Native test evidence and traceability | 10/10 PASS in owner screenshot; synthetic verifier tests 9/9 passed at e807bbc; installed EX5 verifier 2/2 PASS at 27bcf34; fresh native 10/10 and two successive aligned M1 bars observed; post-run hash and configuration confirmation pending (#13, #14) |
| GAP-010 | P1 | Branch protection not verified | Owner action |
No gap closed without evidence. Do not call V0.1 accepted.

## Local evidence (2026-12-07)
Python 3.13.5: 10/10 existing unit tests passed after recreating the four retrieved Python files verbatim in an isolated local directory; not a Git checkout or MQL5 test. Command: `python -m unittest discover -s tests -v`. File SHA256: bar_sync.py c2659cb1052b3d03045af84adfa849ca57dd0e0cbf8073535c1e325ef80d8941; manifest.py 5fd351df789135b8b8f8b074402a6e12229630eaf119c2b2f9de67aa4eca6d90; tests/test_bar_sync.py 22d2e1a6212153f0a909c440099c65d127e567f167f747d85f7af63d456b41d9; tests/test_manifest.py 5353b2e3d5d952f703f74662b8beddd7aab4298b6b9abee0cf429ebc45a3a334.

## Risk reference increment (#5) and build readiness (#13)
Owner reports Windows MT5 and MetaEditor installed; remote execution not available in this chat. Compile and native test evidence still required. Offline central risk reference and synthetic tests added; GAP-003 remains open (no broker integration, persistence, currency exposure or margin gate). No policy limits approved by this increment.

## First Windows compilation (owner-reported, 2026-12-07)
Python 3.14.6 on Windows: 29 tests passed. MetaEditor ForexBots: 0 errors, 1 warning (68, version property), code generated, 619 ms, X64 Regular. Strict quality gate stopped before FxCoreTests compilation. Version property normalized to 0.100; recompile required. Exact build revision and compiler version not independently captured for this failed run. GAP-002 and GAP-008 remain open.

## Second Windows compilation (owner-reported)
Revision d3e20d2: ForexBots 0 errors, 1 warning (68), 582 ms, X64 Regular. 0.100 did not resolve warning. MetaQuotes administrator explicitly states major version must be at least one (https://www.mql5.com/en/forum/393733/page1004, post 10036); official Market publishing article https://www.mql5.com/en/articles/385 uses 1.00. Set compiler metadata to 1.00, retain V0.1 maturity and observation-only behavior. Both strict builds and native runtime still pending.

## Third Windows build (owner-reported)
At revision 94cc621, wrapper printed Compilation evidence after compiling both targets and writing build-evidence.json. This indicates strict zero-error/zero-warning and fresh EX5 checks passed. Raw summaries, compiler version and hashes not yet inspected. No native tests executed. CI run 47852861661 independently verified 29 Python tests at that revision. Keep GAP-002 open pending manifest review and GAP-008 open pending runtime evidence.

## Manifest review
Owner-supplied manifest reviewed: revision 94cc62189a0bd5f827d2531d7c2005a6907e49897e51d6cc0c1af0ad8045b936, UTC 2026-12-07T15:22:58Z, MetaEditor 5.0.0.6380; ForexBots 0 errors/0 warnings (567 ms), FxCoreTests 0 errors/0 warnings (404 ms); both exit codes 1, both EX5 and log hashes reported. Native tests not_run. Hashes not independently recomputed from binaries. Raw manifest retained privately.
| BUG-009 | P2 | Build JSON contains PowerShell provider metadata and local paths | Plain-string summaries verified for both targets at 27bcf34; observed defect resolved (#13) |

## Native runtime evidence
Owner-supplied MT5 Experts screenshot reviewed, terminal-displayed 2026-12-07 22:42:14.705, FxCoreTests (EURUSD,M5): all ten named checks PASS; FXTEST SUMMARY checks=10 failures=0. Runtime output observed, exact installed EX5 hash, revision and script return code not supplied; build manifest for this run not yet linked. No trade permission inferred beyond tested FxMaySubmitOrders false.

## Initial observation integration evidence
Owner MT5 Experts screenshot reviewed (terminal-displayed 2026-12-07 22:47–22:50): M5 single-symbol FXOBS/FXSYNC, H1 EURUSD and GBPUSD FXOBS for bar 2026-12-07 16:00, both spreads 4 points, FXSYNC symbols=2 at 22:49:46.129. Automated trading disabled message at 22:49:43.547; second GBPUSD H1 instance reports exclusive observation lock unavailable at 22:50:11.075, consistent with intended single-writer behavior. Initial positive-path synchronization and lock rejection observed; no extended deduplication, stale/disconnect, restart, checkpoint, account-switch or lock recovery evidence yet. Exact installed binary hash/revision and account mode not shown in screenshot. Chart log time and bar server time not assumed same timezone.

## Checkpoint smoke evidence
Owner screenshot 2026-12-07: two FX2 global variables with identical value 1796659200 displayed at 22:54, demo observer initialized again at 22:54:36; both symbols logged bar 16:00 again after earlier session at 22:51–22:52. Checkpoint creation observed; earlier scope and full key names not established. Same-scope restart deduplication remains inconclusive. Repeat with unchanged scope/account/symbol/timeframe within same closed bar; capture FXOBS and FXSYNC after restart. No raw screenshot or account identifiers published.

## Restart observation evidence
Owner screenshots reviewed: configured two symbols, nonempty unchanged test scope and H1; two FX2 variables retained value 1796659200 at 22:56. Successful initialization at 22:55:51 and 22:56:54; subsequent displayed log shows EURUSD FXOBS at 23:01:08.971 and GBPUSD FXOBS at 23:01:26.968 for new closed bar 17:00, no repeated 16:00 FXOBS in displayed interval. Normal reinitialization and resumed observation supported; checkpoint deduplication remains provisional because no valid aligned scan for old bar was shown after restart. No FXSYNC for new bar shown yet. Exact runtime artifact linkage, terminal process restart and disconnect tests pending. No account identifiers or screenshots published.

- BUG-010 (P1, governance #9): valid multi-row project plan rejected with integer validation error in owner Windows test at ab0bcd0. Object-envelope parser normalization passed four owner Windows regression cases at b745ec2; observed defect resolved, underlying enumeration mechanism inferred; write integration pending. No project writes in failing test.

Owner Experts screenshot 2026-12-08 terminal display: fresh FxCoreTests at 01:01:45.104, 10 PASS, checks=10 failures=0. Prior installed hash verification at 27bcf34 supports linkage; post-run hashes, explicit demo/reload confirmation and script return code not yet supplied. ForexBots EURUSD/GBPUSD FXOBS and FXSYNC symbols=2 for 20:00 and 20:01 server bars (2026-12-07), FXGAP from 19:54 to 20:00 on both (diagnostic only). Reinitialization at 01:02:40.959 reports observation only/orders disabled, then both observations and FXSYNC for 19:00; likely timeframe/input change (H1 default), not established by chart label; do not infer timestamp regression across sessions or claim persistent deduplication. Need explicit input screenshot, same-scope/timeframe restart and post-run hashes. No private paths or raw screenshots published.

Owner M1 validation evidence (terminal display 2026-12-08): Inputs screenshot confirms EURUSD/GBPUSD, nonempty TESTM1 scope, PERIOD_M1. Eight consecutive complete bars 20:17–20:24 (server bar time Dec 7) with 16 FXOBS and eight FXSYNC; no duplicate FXOBS shown. Same-bar EA reinitialization at 01:29:22.928: both FXOBS and FXSYNC for 20:28 before restart, FXSYNC for same bar after restart at 01:29:34.935 without duplicate FXOBS; 20:29 and 20:30 complete. Symbol-level persistent deduplication observed; portfolio FXSYNC remains session-local. Later checkpoint screenshot and reinit at 01:33:47.959 followed by complete bars 20:33/20:34 support normal recovery; full process exit not independently established. Interruption: last FXSYNC 20:39 at 01:40:06.618; no new observation shown until 01:54:20.671; both FXGAP 20:39 to 20:53, complete aligned bars 20:53–20:55, no reinit in displayed interval. Owner confirms Journal PASS; raw Journal not inspected. Disconnect/reconnect observed with owner confirmation; stale connected quote, clock skew, cold history, crash recovery, post-run hashes and H1 regression remain pending. No private identifiers or screenshots published.

- GAP-011 (P1, #15): daily Experts snapshots can omit initialization and buffered log events. V1 owner Windows integration observed; V2 unscoped candidates and explicit ordered multi-file analysis implemented with 56/56 CI at 8013426. Dated collection helper positive-path Windows validation observed at b10f21b; completeness, actual session identity and artifact linkage remain open.

- BUG-011 (P1, #15): collector invoked multiple Python executable paths as one command in owner Windows integration. Fix c44ab36 selects one application and supports explicit executable path. Observed defect resolved on owner Windows at b10f21b: explicit and default interpreter selection both produced matching schema V2 reports without error. V2 real-snapshot parsing and prior 56/56 Windows Python tests observed. Other collector failure paths remain untested.

Owner Windows transcript at reviewed collector revision b10f21b reports successful two-day collection and schema V2 parsing. Scoped and unscoped alignment candidates were produced; no malformed events or truncated tails reported. Aggregate diagnostics include gaps, slow cycles and lock rejection; attribution to individual sessions and configurations remains pending. No raw logs or private operational counts published. Cross-day collection positive path supported, but continuity, complete session identity, artifact linkage and runtime acceptance remain unverified. GAP-011 and issue #15 remain open. No new unit tests executed.

V3 (#15): conditional FXSLOW statistics implemented, 62/62 CI PASS at 317e694. GAP-011 and workload BUG-008 remain open; actual Windows V3 results, per-operation attribution and full timer distribution pending. GAP-008 post-run disk verification remains pending.

BUG-008 / #11 #15: Owner Windows transcript at 2f5ee7e confirms schema V3 two-day collector success; scoped slow-event statistics populated and prior V2 aggregate counters consistent. Actual duration values and operational counts retained privately. Workload BUG-008 remains open: threshold exceedance supported, attribution and total cycle denominator absent. Official OnTimer/EventSetTimer documentation confirms timer events are not queued while pending or processing; CopyRates may wait for history readiness until timeout. MarketData is a hypothesis, not confirmed root cause. Windows 62-test regression not supplied; post-run EX5 verification pending.

BUG-008 / GAP-011: V4 telemetry and parser implemented; Python CI #67 67/67 PASS at 5727abd. Native build, native tests, overhead/parity and real telemetry evidence pending. GAP-008 remains open; no loaded runtime identity established.

V4 strict Windows compile and Python regression supported by owner transcript at f3d38b8; BUG-008, GAP-008 and GAP-011 remain open pending native runtime and provenance.

GAP-008 (#14): Owner Windows transcript confirms terminal64 process not found and both installed EX5 SHA256 comparisons against previously recorded build revision 27bcf34 returned True after the observation run. Post-run disk hash match 2/2 supported; original build manifest not located in searched temporary directories. Full archive/compiler-log/staged verification could not be repeated. Loaded runtime identity and native script return code remain unverified; GAP-008 remains open. Preserve old binaries and evidence before any V4 replacement.

Owner Windows verifier transcript confirms full pre-run V4 artifact verification 2/2 at build revision f3d38b8, after baseline backup and installation with terminal64 absent in process check. Source archive, saved compiler logs, manifest revision, staged and installed EX5 hashes passed existing verifier. Disk-only consistency; native runtime identity, script execution, OFF/ON parity, overhead and post-run V4 hashes pending. No release acceptance inferred.

Owner-supplied Experts transcript shows all 16 native FxCoreTests checks PASS and summary checks=16 failures=0, including six PerformanceMonitor accumulator checks, following recovered f3d38b8 installed disk verification. Script return code, explicit account-mode confirmation and independent loaded binary identity not supplied. Build manifest native_tests=not_run remains immutable; runtime evidence recorded separately. EA integration, full and partial FXPERF windows, OFF/ON parity, overhead and post-run hashes pending. No release acceptance.

Owner-supplied Experts excerpt after V4 native checks supports telemetry-enabled demo-style positive-path integration: multiple consecutive full 60-entry FXPERF windows, completed/early-exit conservation, phase sums within total, no reported overruns in these windows, and consecutive two-symbol FXOBS/FXSYNC candidates. Actual operational counts, durations, symbols and timestamps retained privately. Account mode and inputs not independently confirmed. Partial-window emission, isolated telemetry-OFF evidence, controlled tester parity, overhead, actual offline parser run on this log and post-run artifact verification remain pending. Low observed workload does not establish cause or resolution of earlier slow cycles. BUG-008/GAP-008/GAP-011 remain open.
