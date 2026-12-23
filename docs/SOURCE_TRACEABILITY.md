# Source traceability
Checked 2026-12-07. Original implementation only; no external code copied.
| ID | Primary source | Design decision | Evidence required |
|---|---|---|---|
| SRC-01 | https://www.mql5.com/en/docs/dateandtime/timecurrent | Last quote clock is not wall clock | Quiet market/stale data |
| SRC-02 | https://www.mql5.com/en/docs/dateandtime/timetradeserver | Estimated server time in demo; tester simulated time; local clock dependency | Clock skew/disconnect |
| SRC-03 | https://www.mql5.com/en/docs/series/copyrates | Request history, verify count, then synchronization; shift 1 | Cold start, delayed history |
| SRC-04 | https://www.mql5.com/en/docs/globals | Shared terminal scope, four-week inactivity expiry | Restart, collision, expiry |
| SRC-05 | https://www.mql5.com/en/docs/trading/ordercalcprofit | Account-currency estimate, not realized loss | Broker matrix |
| SRC-06 | https://www.mql5.com/en/docs/constants/environment_state/marketinfoconstants | Explicit broker metadata and volume constraints | Invalid metadata, grid boundaries |
| SRC-07 | https://www.mql5.com/en/docs/event_handlers/ontimer | Event handling and queue behavior; prior research register | Workload test |
For each change record source, requirement, original design, code path, fixture, observed result and limitation. Community articles are leads, not API authority or profitability proof. See knowledge/MQL5_COMMUNITY.md.

| SRC-08 | https://www.mql5.com/en/docs/account/accountinfointeger and https://www.mql5.com/en/docs/account/accountinfostring | Local account/server namespace, no identity logging | Account switch and namespace tests |
| SRC-09 | https://www.mql5.com/en/book/common/files/files_open_close and https://www.mql5.com/en/docs/files/fileopen | Exclusive file handle without sharing flags; one observer per terminal | Second instance, release and restart |
| SRC-10 | https://www.mql5.com/en/docs/event_handlers/onstart | Native script return code and log evidence | Compile/run FxCoreTests |

## Build infrastructure (#13)
- https://www.metatrader5.com/en/metaeditor/help/beginning/integration_ide — command-line compile and log; require actual compiler evidence.
- https://www.metatrader5.com/en/metaeditor/help/development/compile — executable generation and error handling.
- https://www.mql5.com/en/book/intro/edit_compile_run — MQ5 to EX5 and manual F7 fallback.
- https://www.mql5.com/en/articles/9266 — community batch compilation lead, no code reused.
- Independent design: stage committed files, validate exact revision and fresh EX5, hash artifacts; /inc compatibility and PowerShell runtime pending.

## Central risk reference (#5)
- https://www.mql5.com/en/docs/constants/environment_state/accountinformation — equity and margin amounts in account currency; margin level in percent. Verified 2026-12-07.
- https://www.mql5.com/en/docs/trading/ordercalcprofit — estimated P/L in account currency; failure and market dependence. Verified 2026-12-07.
- Independent Python Decimal model in research/python/central_risk.py; synthetic tests in tests/test_central_risk.py. Not a broker adapter or trading permission. Persistence, account snapshot completeness, cash-flow reconciliation and margin/exposure checks remain separate requirements.

- https://www.mql5.com/en/docs/constants/errorswarnings/warningscompile and https://www.mql5.com/en/book/basis/preprocessor/preprocessor_properties — warning 68 and version format; normalize property to 0.100 and verify with installed compiler. No release/version scope change.

- Warning 68 follow-up (#13): https://www.mql5.com/en/forum/393733/page1004 (MetaQuotes administrator post 10036: major >=1); https://www.mql5.com/en/articles/385 (1.00 example). Prior 0.100 fix failed on owner compiler. Use 1.00 metadata only; verify actual compile.

## Evidence parser (#15)
Source: ForexBots.mq5 at b6a69fb, exact Print/PrintFormat strings; MT5 journal and data folder documentation linked in EVIDENCE_PIPELINE.md. Synthetic tab-separated envelope assumption requires Windows validation. CI #60/#61 47 tests passed. No raw logs copied into repository.

V2 (#15): cross-day session continuity and unscoped candidate rules are original design, not MT5 guarantees. CI #63 exact source verified 56/56; collection helper uses explicit date selection, no proof of atomic copy or session identity. Windows V2 evidence pending.

Collector executable resolution (#15): https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/get-command and https://learn.microsoft.com/powershell/module/microsoft.powershell.core/about/about_command_precedence . Select one application or explicit executable; regression on owner Windows pending.

V3 (#15): ForexBots.mq5 at b6a69fb, GetTickCount64 delta and FXSLOW threshold; original nearest-rank and integer mean design, CI #65 62/62. No complete timer sampling.

Workload follow-up: https://www.mql5.com/en/docs/event_handlers/ontimer and https://www.mql5.com/en/docs/eventfunctions/eventsettimer (pending/processing timer events not queued); https://www.mql5.com/en/docs/series/copyrates (EA history readiness and timeout); https://www.mql5.com/en/docs/common/getmicrosecondcount (elapsed microseconds since program start). Proposed independent instrumentation: count all handler entries and outcomes, aggregate durations and phase timings; distinguish measured duration from queue latency, never infer skipped event count. Validate instrumentation overhead and unchanged observation behavior before acceptance.

V4 (#11 #15): original opt-in fixed-window instrumentation using GetMicrosecondCount, EventSetTimer and existing ForexBots observation body. See PERFORMANCE_TELEMETRY.md. Python CI #67 67/67; native validation pending.

V5 (#15 #11): original segment/latency design from existing ForexBots PrintFormat contract and owner-observed Experts envelope; strict same-snapshot HH:mm:ss.fff clock parsing, no broker-time subtraction. CI #69 77/77 PASS. Native clock provenance and real V5 integration pending.

V6 (#15 #11): original offline diagnostics derived from existing ForexBots FXGAP PrintFormat, checkpoint-before-observation and aligned-bar emission contract. Broker bar timestamp difference in minutes, not elapsed outage. Mutually exclusive prior-observation counts, not causal labels. CI #71 87/87 PASS; Windows validation pending.

V7 (#13 #14 #15): original offline candidate validator from inspected FxCoreTests.mq5 in feature/v0.1-core-foundation and feature/evidence-pipeline; exact ordered Check names and Print/PrintFormat contract, not inferred from summary alone. CI #73 100/100 PASS at badb8c3. Native identity, script return code and Windows V7 log acceptance remain pending.

V8 (#11 #13 #15): official https://www.metatrader5.com/en/terminal/help/start_advanced/journal and https://www.metatrader5.com/en/terminal/help/start_advanced/structure establish log directories and local clock. Community https://www.mql5.com/en/forum/522406, https://www.mql5.com/en/forum/387330 and https://www.mql5.com/en/forum/355454 illustrate message variants only. Original strict Journal parser, no external code or raw logs copied. CI #75 112/112 PASS at 259c97b; Windows actual format coverage pending.

V8.1 (#15): original lexical diagnostic design derived from inspected V8.0 parser and owner-reported unknown Network aggregate; no new external format claims or raw message samples. CI #77 122/122 PASS. Hints do not establish semantic recognition; local validation pending.

V8.2 (#11 #15): original temporal candidate design from inspected V7 Experts and V8.1 Journal parser contracts; reuse private interval callback and strict local log clock, no broker bar clock subtraction. Fixed 10-second after window is an unvalidated engineering assumption. CI #80 134/134 PASS at bc2b350. Windows real-log validation pending.

V8.3 (#11 #13 #15): original lifecycle proximity design based on existing Journal START/SCRIPT/SCRIPT_OTHER and Experts INIT/GAP/NATIVE_SUMMARY contracts, not a new platform message grammar. Fixed 60-second window unvalidated empirically. CI #82 146/146 PASS at 0ce7ac5.

V8.4 (#15): original fixed reason diagnostics derived from V8.3 _proximity implementation and existing bisect ordering contract. No new MT5 format or causal claims; synthetic tests at 5ee4236, implementation 4fa38f4, verification pending.

V8.4 implementation 4fa38f4: push CI #84 run 49139939064 job 151162269688, exact revision 157 tests in 0.038s OK, actual job log inspected. Windows schema 3 regression and paired historical snapshot validation pending; no release acceptance or GAP closure.

V8.5 (#15): boundary provenance and timestamp tie diagnostics specified at fc6b122, 14 synthetic tests at 6540f34, implementation at f718b91. Exact push CI #86 run 49140685997 job 151164665879: 171 tests in 0.073s OK, actual job log inspected. Correlation schema 4 preserves schema 3 reason/outcome semantics; fixed labels derived solely from existing Journal START/STOP/SHUTDOWN/SCRIPT/SCRIPT_OTHER grammar and existing sorted-clock guards. Latest applicable blocking boundary or precedence-selected equal boundary classified; same-clock distinct types mixed, independent tie-kind counters. No raw data, new platform semantics, inferred ordering or guard relaxation. Windows regression and paired historical validation pending. GAP-006/GAP-008/GAP-011/BUG-008 remain open; release INCONCLUSIVE.

V8.6 (#15): provisional fixed lexical hints for exclusively unknown selected lifecycle boundaries specified at e159bed, 13 synthetic tests at f207cbc, implementation at ad0d4d5. Correlation schema 5 preserves schema 4 guards, outcomes, reasons, provenance and ties; hints are not verified semantics. Raw selected messages unavailable to development agent; private local review and Windows verification pending. No MQL5/EX5/risk changes or GAP closure; release INCONCLUSIVE.

V8.6 verification: exact implementation ad0d4d5, push CI #88 run 49141512969 job 151167301102, 184 tests in 0.032s OK, actual job log inspected. Windows regression, historical paired-log hint validation and private semantic review pending. No release acceptance or guard relaxation.

V8.7 (#15): private selected-boundary locator review specified at 19702db, nine synthetic tests at 922c846, implementation at eb04589. Default correlation schema 5 unchanged. Explicit private-review wrapper fingerprints exact consumed bytes and identifies selected exclusively unknown Journal records with deduplicated locators and attribution counts, capped at 200 returned locators. No raw messages emitted. Source: MT5 platform logs help and Python 3.11 hashlib documentation; locator design original. CI verification and owner Windows review pending; no grammar or guard change, no GAP closure.

V8.7 CI verification: implementation eb04589, push CI #90 run 49465502747 job 152272817420, exact checked-out revision and actual job log: 193 tests in 0.046s OK. Default correlation schema 5 remains unchanged; opt-in private review schema 1 locators and fingerprints must remain local. Windows regression, CLI integration and manual semantic review remain pending. Digest identifies consumed bytes only, not authenticity or atomic capture. No grammar changes, guard relaxation, risk changes, release acceptance or GAP closure.

V8.8 (#15) implementation: spec fd085b3, synthetic correlation tests 53ec639, shared Journal classifier 188915b, correlation consumer b9d47cc, test schema alignment 6ada144, Journal parity tests 6092be5. Correlation schema 6 adds only terminal_environment and terminal_data_path provenance buckets and recognizes bounded removed (result code signed-32-bit) as script_removed; Journal schema 2 counters stay as before except recognized removal correctly increments native_script_remove_count. Default private review remains opt-in and excludes recognized shapes. The classifier treats all Terminal records as active conservative boundaries; reason/outcome, windows, tie precedence and release gate unchanged. No raw private records/paths/identifiers in public source or fixtures. Sources: MT5 official Platform Logs and Files/Folders help; Python re.fullmatch documentation; historical semantic samples reviewed privately by owner (shape-level only, not platform-wide grammar proof). CI #93 failed 18 legacy schema assertions immediately after first implementation; revised test expectations at 6ada144 and exact CI #94 passed 203 tests. Exact CI #95 at 6092be5, run 49830639408 job 153537363103: 207 tests in 0.147s OK; actual job log/checkout SHA inspected. Historical Windows replay, live parser acceptance, EX5/runtime identity and owner approval pending; GAP-006/GAP-008/GAP-011/BUG-008 open; release INCONCLUSIVE. Dashboard synchronization requires owner-assisted CLI.

V8.8 final shared-classifier alignment: Journal Terminal counting now calls the same terminal_type classifier as correlation (74a400a), preserving journal schema 2 counters and conservative unknown treatment. Exact push CI #96 run 49830877453 job 153538209481 checked out 74a400ab40d3f44639b964a8c0431ce3db94ee8861ada92329436b127de4593a; job log Ran 207 tests in 0.031s, OK. Prior #95 207 pass also inspected. Owner Windows same-day historical replay and private review required; no runtime/guard/risk acceptance or GAP closure.

V8.8 owner Windows verification: checkout expected documentation head a651b3eb6248b09d8178ed2d336c07c79692e9abcf84596a96b6a159a7d860ab after prior failed remote-tracking ref; exact HEAD confirmed, local Python regression 207 tests in 0.081s OK. Two same-day historical correlation schema-6 replays match prior outcome/reason/tie counts, while previously unknown selected Terminal boundary provenance is now mixed_types and previously unknown script boundary is script_removed, consistent with new shared grammar. All unknown-hint buckets clear in this sample. This is observed private owner transcript, not independent replay by agent. Private-review --private-review V8.8 replay, fresh snapshot integrity confirmation, loaded artifact identity, cross-broker MT5 evidence and owner acceptance still pending. Do not publish raw logs, user paths, device identifiers or operational counts. No guard changes; release INCONCLUSIVE, GAP-006/008/011 and BUG-008 remain open. Dashboard owner-assisted sync outstanding.

GAP-008 phase-two disk continuity (#14): existing strict tools/verify-mql5-artifacts.ps1 extended with opt-in private BEFORE/AFTER receipts; no duplicate EX5 verifier. Fixed, private receipt schema binds full build revision, manifest/archive SHA256 and both installed EX5 SHA256 values. New read-only research/python/artifact_receipt.py rejects invalid or mismatched receipts and only returns DISK_CONTINUITY_MATCH / runtime_identity UNVERIFIED / release_gate INCONCLUSIVE. Synthetic Python tests (12 new) and PowerShell synthetic receipt tests (3 new checks) added; source references Microsoft Get-FileHash and MT5 Data Folder. Python exact-revision CI verified separately; Windows PowerShell regression and owner pre/post stable demo receipts pending. This is disk continuity only: no loaded process proof, no signed provenance, no EX5/runtime acceptance; do not close GAP-008, merge or release. Private dashboard sync remains owner-assisted.

Evidence Manager V1 (#14) implemented as local Windows single-entry menu: research/python/evidence_manager.py and tools/FX-EA-Evidence.cmd. Reuses existing strict MQL5 verifier and private receipt comparator; defaults read-only, AFTER requires process-absent check and manual YES, never overwrites before/after, never starts MT5 or trades. Private config outside public repo, no secrets or raw paths published. Twelve synthetic Python tests added; exact run #102 at 700fc6f9fb24f36d951955d2318618349870b4fea475ad6fc3cddf28c484f6db job 158207914723 passed 231 tests in 0.053s OK, actual CI log inspected. Windows launcher/PowerShell integration and demo paired receipts remain owner-pending. No runtime identity, GAP closure, merge or release acceptance; gate INCONCLUSIVE. Project dashboard sync owner-assisted.
