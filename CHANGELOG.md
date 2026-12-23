# Changelog
## 0.0 — Project foundation
- Establish MT5/MQL5 execution and Python research direction.
- Add architecture, roadmap, risk framework, validation protocol, knowledge catalog, strategy template and agent rules.
- Add public repository safeguards and initial work planning.
- No executable EA, compiler evidence, backtest or live deployment included.

## Unreleased — V0.1 observation prototype
- Add centralized governance, public community source register and draft observation-only EA.
- Add latest-only multi-symbol synchronization barrier, gap and timer diagnostics (#11).
- Add Python reference fixtures and CI configuration; MT5 runtime evidence pending.

- Add opt-in terminal-local observation checkpoints, trade intent validation and preliminary broker-aware sizing; order submission remains disabled (#1 #5).
- CI run 47672828367 failed before tests at missing merge ref; checkout now targets explicit head SHA, retest pending.

- Quality stabilization (#12): connection and quote clock guards, history request before sync check, reject regressed bars, reuse scan arrays, validate broker metadata and adjust CI checkout with exact revision verification. Runtime evidence pending.

- Add account/server checkpoint namespace, terminal-local exclusive observation lock, account-context guard and native MQL5 test script. Add project instructions mirror; native runtime evidence pending.

- Add isolated Windows MetaEditor build wrapper and evidence protocol (#13); compilation remains unverified.

- Add offline Decimal central risk evaluator and 19 synthetic acceptance tests (#5); no order authorization. Owner reports MetaEditor installed; local compile evidence pending (#13).

- Normalize EA version property to 0.100 in response to actual MetaEditor warning 68 (#13); first owner-reported EA compile had zero errors, one warning. Retest pending.

- Correct warning 68 root cause: positive major version metadata 1.00, following second owner-reported compile (0 errors, 1 warning). Project remains unreleased V0.1 (#13).

- Record owner-reported successful strict MetaEditor build wrapper at 94cc621 (both EA and test script); raw evidence review and native runtime pending. Reconcile roadmap with current milestones (#13).

- Review supplied Windows build manifest: both MQL5 targets zero errors and warnings at 94cc621; native tests pending. Fix summary serialization to avoid incidental PowerShell metadata (#13).

- Record first native FxCoreTests runtime: 10/10 PASS, owner screenshot reviewed; exact artifact linkage pending (#13). Next: multi-symbol observation smoke.

- Record initial two-symbol H1 synchronization and second-instance lock rejection from owner MT5 screenshot (#1 #11 #12 #13); runtime artifact linkage and remaining smoke tests pending.

- Record checkpoint creation evidence; same-scope restart deduplication remains inconclusive (#1 #12).

- Record successful EA reinitialization and resumed H1 observation on both symbols; persistent same-bar deduplication remains provisional (#1 #11 #12).

- Record owner-verified GitHub Projects initialization and field synchronization; dashboard reconciliation protocol added (#9). View/workflow verification and reusable sync helper remain pending.

- Add local explicit-plan GitHub Projects reconciliation helper and acceptance protocol (#9); dry-run default, acceptance protection, per-write readback; PowerShell and live integration pending.

- Record nine owner-observed project sync checks and multi-row JSON defect; normalize parser and add dry-run regression fixture (#9). Retest pending.

- BUG-010: owner Windows regression 4/4 passed at b745ec2; observed multi-row defect resolved. Write/readback and workflow verification pending (#9).

- Record owner-confirmed Apply no-op (zero changes); open #14 for installed EX5 provenance verification and legitimate dashboard auto-add/write integration (#9 #13).

Owner Windows CLI transcript at b745ec2 confirms Issue #14 appeared with Todo, six explicit field changes previewed and applied, SYNC COMPLETE: 6/6 (per-write readback). Auto-add and default Todo observed for this issue. Post-write repeat and owner Approval initialization not yet evidenced; reopen/sub-issue/PR workflow triggers and concurrent failure paths untested. Python CI #46 at 96c6a77 success.

- Add read-only installed/staged EX5 verification and nine synthetic fixture cases (#14); Windows tests pending. Record owner-confirmed post-write no-op and approval initialization (#9).

- Record owner Windows synthetic artifact verification tests 9/9 PASS at e807bbc (#14); real build/install/runtime evidence pending.

- Record strict Windows build 2/2 at 27bcf34 and BUG-009 summary serialization verification; actual installed hash and native runtime pending (#13 #14).

- Record owner installed EX5 verification 2/2 PASS at 27bcf34; fresh native runtime pending (#14).

- Record fresh native 10/10 and two successive aligned M1 bars from owner screenshot after verified install; post-run hash, input confirmation and restart tests pending (#1 #11 #14).

- Record extended M1, same-bar EA restart deduplication and reconnect recovery evidence; Journal PASS owner-confirmed, raw log not inspected (#1 #11 #12).

- Add offline MT5 Experts aggregate evidence parser and 18 synthetic tests (#15); CI #60 47/47 PASS. Add CI job summary preserving test exit code; CI #61 47/47 PASS. Windows integration pending.

- Add V2 unscoped candidate analysis and consecutive snapshot support; 9 new fixtures, CI #63 56/56 PASS. Add explicit dated offline PowerShell collector (Windows runtime pending) (#15).

- Fix collector multiple Python application discovery; support explicit PythonPath (#15). Windows V2 Python tests and snapshot analysis observed; collector retest pending.

- Record owner Windows collector regression at b10f21b: both interpreter-selection routes succeeded with matching aggregate reports; observed BUG-011 resolved (#15).

Owner Windows transcript at reviewed collector revision b10f21b reports successful two-day collection and schema V2 parsing. Scoped and unscoped alignment candidates were produced; no malformed events or truncated tails reported. Aggregate diagnostics include gaps, slow cycles and lock rejection; attribution to individual sessions and configurations remains pending. No raw logs or private operational counts published. Cross-day collection positive path supported, but continuity, complete session identity, artifact linkage and runtime acceptance remain unverified. GAP-011 and issue #15 remain open. No new unit tests executed.

- Add schema V3 slow-event duration statistics and six regression fixtures; CI #65 62/62 PASS. Windows validation and post-run EX5 verification pending (#15 #14).

- Record owner Windows V3 real-log performance analysis; workload attribution remains open (#11 #15).

- Add opt-in MQL5 performance accumulator, six native checks, FXPERF schema and five Python regression tests (#11 #15); CI #67 67/67 PASS. Native build and runtime pending.

- Record owner Windows V4 regression 67/67 and strict two-target build, zero errors/warnings at f3d38b8; native tests not run (#11 #13 #15).

- Record baseline post-run installed EX5 hash match 2/2 at 27bcf34; original manifest not located, GAP-008 remains open (#14).

Owner Windows transcript confirms baseline EX5 backup outside repository and temporary directory, both backup hashes matching previously recorded baseline revision 27bcf34. V4 build evidence copied to persistent local storage, manifest present, both staged EX5 hashes match recorded f3d38b8 build values. Terminal process not found in supplied check. Installation and full V4 artifact verification pending; no runtime identity or release approval inferred. Local paths withheld.

Owner Windows verifier transcript confirms full pre-run V4 artifact verification 2/2 at build revision f3d38b8, after baseline backup and installation with terminal64 absent in process check. Source archive, saved compiler logs, manifest revision, staged and installed EX5 hashes passed existing verifier. Disk-only consistency; native runtime identity, script execution, OFF/ON parity, overhead and post-run V4 hashes pending. No release acceptance inferred.

Second Windows environment: owner transcript confirms checkout 336df13, Python 3.14.6 regression 67/67 in 0.080s, strict two-target MetaEditor 5.0.0.6380 build at 2026-12-10T03:29:39.7385436Z, both 0 errors/0 warnings and exit code 1, nonempty staged EX5. Binary hashes differ from previous environment; cause not established. Expected installed target paths absent in supplied hash attempt; terminal data root must be confirmed before installation. Previous machine evidence is not transferable runtime acceptance. New manifest native_tests=not_run; persistent storage, artifact verification and native tests pending. No private paths or identifiers published.

Owner transcript following environment migration confirms recovered f3d38b8 build manifest, both staged and installed EX5 hashes matching previously recorded values, and full artifact verifier reporting PASS 2/2, disk files only. Source checkout 336df13 is distinct from installed build revision f3d38b8. Separate 336df13 build evidence was not located in the searched temporary location; recovered original V4 artifacts used instead. Machine continuity and loaded runtime identity not independently established. Native 16 checks, telemetry OFF/ON parity, overhead, real FXPERF and post-run verification remain pending. No private paths, identifiers or runtime counts published.

Owner-supplied Experts transcript shows all 16 native FxCoreTests checks PASS and summary checks=16 failures=0, including six PerformanceMonitor accumulator checks, following recovered f3d38b8 installed disk verification. Script return code, explicit account-mode confirmation and independent loaded binary identity not supplied. Build manifest native_tests=not_run remains immutable; runtime evidence recorded separately. EA integration, full and partial FXPERF windows, OFF/ON parity, overhead and post-run hashes pending. No release acceptance.

Owner-supplied Experts excerpt after V4 native checks supports telemetry-enabled demo-style positive-path integration: multiple consecutive full 60-entry FXPERF windows, completed/early-exit conservation, phase sums within total, no reported overruns in these windows, and consecutive two-symbol FXOBS/FXSYNC candidates. Actual operational counts, durations, symbols and timestamps retained privately. Account mode and inputs not independently confirmed. Partial-window emission, isolated telemetry-OFF evidence, controlled tester parity, overhead, actual offline parser run on this log and post-run artifact verification remain pending. Low observed workload does not establish cause or resolution of earlier slow cycles. BUG-008/GAP-008/GAP-011 remain open.

Owner-supplied FXPERF excerpt supports final nonempty partial-window emission following full-window smoke evidence. Counter conservation, elapsed bounds and phase sums consistent; no reported overruns or early exits in supplied windows. Deinitialization trigger inferred from test sequence, not independently observed. Actual operational values retained privately. Isolated OFF segment, controlled parity and overhead, offline real-log parser execution and post-run artifact verification remain pending. BUG-008/GAP-008/GAP-011 remain open.

Owner-supplied schema V4 collector JSON from a real Experts snapshot confirms valid FXPERF aggregation, including full/partial windows, consistent entry/outcome and phase totals, no malformed events, truncated tails or reported overruns. Daily aggregate includes additional windows and mixed session scopes; exact window provenance and completeness are not established. Scoped and unscoped alignment candidates remain distinct; gap diagnostics require attribution. Offline parser positive-path integration supported, not independent raw-log inspection. OFF evidence, controlled parity/overhead, historical slow-cycle attribution and V4 post-run verification remain pending. BUG-008/GAP-008/GAP-011 remain open; release INCONCLUSIVE. No private operational values published.

- Add schema V5 anonymous segment reports and conservative synchronization latency; ten regression tests, CI #69 77/77 PASS. Real-log validation pending (#15 #11).

Owner Windows transcript confirms V5 regression 77/77 in 0.057s and schema V5 real-log collector output. Common V4 aggregate fields match prior owner report; segment observation/sync/gap/performance sums reconcile, scoped/unscoped latency samples match alignment candidate counts, all supplied candidates measurable under V5 rules. Performance windows and gap events attributed to distinct observed segments. An unmatched scoped synchronization without observations requires checkpoint/reinitialization investigation; no causal conclusion. Segment configuration, true instance identity, complete raw-log provenance and exact Windows checkout revision not independently confirmed. All operational counts and latency values retained privately. OFF/ON controlled parity, overhead, historical slow-cycle attribution and post-run artifact hashes remain pending. BUG-008/GAP-008/GAP-011 remain open; release INCONCLUSIVE.

- Add schema V6 gap duration statistics and exclusive alignment outcomes, global/scoped/unscoped and segment attribution; ten additional tests, CI #71 87/87 PASS. Real-log validation pending (#15 #11).

Owner Windows transcript confirms V6 regression 87/87 in 0.052s and schema V6 real-log collector output. Common V5 aggregate and segment fields match prior report. New gap statistics reconcile to accepted gap events and segment attribution; equal printed bar intervals occur in the same observed segment, not proof of shared downtime. Exclusive alignment outcomes reconcile globally, by scope and by segment, including a scoped no-observations event distinct from gap attribution. Legacy incomplete count intentionally includes unscoped matched events. No causal attribution, verified timeframe, exact Windows revision or raw-log completeness established. Actual operational counts and durations retained privately. V6 positive-path validation supported; post-run artifact verification, OFF/ON parity, overhead, historical slow-cycle attribution and recovery/replay remain pending. GAP-006/GAP-008/GAP-011/BUG-008 remain open; release INCONCLUSIVE.

- Add schema V7 native FXTEST candidate analyzer for known 10/16-check suites; thirteen additional tests, CI #73 100/100 PASS. Windows and real-log validation pending (#13 #14 #15).

Owner-supplied schema V7 collector JSON supports real-log native FXTEST positive-path validation: one complete EXTENDED_16 PASS candidate, observed and reported check/failure counts consistent, no malformed native records. Common V6 aggregate and segment values remain unchanged. Windows 100-test regression transcript and exact checkout revision not supplied; CI evidence remains separate. Native log candidate does not authenticate loaded EX5, script return code, invocation identity or snapshot completeness. Post-run artifact verification and OFF/ON parity remain pending. GAP-008/GAP-011 remain open; release INCONCLUSIVE. Private operational metrics withheld.

- Add independent Journal schema 1 parser and opt-in JournalOnly collector (Experts schema 7 unchanged); twelve additional Python tests, CI #75 112/112 PASS. Windows collector and real-log validation pending (#15).

Owner Windows transcripts demonstrate JournalOnly collector execution on one-day and two-day historical snapshots, Journal schema 1. Recognized loss/authorization pair counts and unmatched counts reconcile; interval sample counts equal paired candidates. No invalid clocks, regressions or truncated tails reported. Unknown Network records remain substantial relative to recognized records; allowlist coverage and actual semantics require private local review before causal attribution. Terminal lifecycle markers and native script load recognized, no native removal marker recognized; absence does not prove script remained loaded. Independent Journal and Experts aggregates do not establish event correlation, outage duration or causes of FXGAP/FXSLOW. Exact Windows checkout and 112-test regression transcript not supplied. Actual operational counts and durations withheld. V8 positive-path collector integration supported; Windows regression, format coverage, post-run artifact verification and OFF/ON parity pending. GAP-006/GAP-008/GAP-011/BUG-008 remain open; release INCONCLUSIVE.

- Add Journal schema 2 fixed-label unknown Network diagnostics and native script other count; ten additional tests, CI #77 122/122 PASS. Windows real-log validation pending (#15).

Owner-supplied Journal schema 2 report supports V8.1 real-log positive-path integration. Common schema 1 values unchanged; total Network count and seven fixed diagnostic bucket counts reconcile exactly. Account, authorization and synchronization hints dominate unknown records; connection hints and unrecognized native script lifecycle warrant private local semantic review. Lexical hints do not establish additional disconnects, successful authorization, script removal or improved semantic coverage. No raw messages or operational counts published. Windows 122-test transcript and exact checkout revision not supplied; CI evidence remains separate. Correlation design must preserve same-day local log clocks, independent broker bar timestamps, unknown-event boundaries and noncausal interpretation. V8.2 proposed next; GAP-006/GAP-008/GAP-011/BUG-008 remain open, release INCONCLUSIVE.

- Add independent correlation schema 1 for same-day FXGAP/FXSLOW log emission proximity to recognized loss-to-authorization intervals; twelve additional Python tests, CI #80 134/134 PASS. Real-log validation pending (#11 #15).

Owner Windows transcript supports V8.2 regression 134/134 in 0.075s and positive-path correlation CLI execution on two historical daily pairs. Recognized paired interval counts reconcile with prior Journal aggregates; supplied gap counts reconcile for the later day, all classified no_candidate under the fixed 10-second emission proximity rule. Neither supplied daily correlation report contains valid slow events; earlier cross-day slow evidence requires separate snapshot provenance reconciliation, not an assumption of resolution. No causal exclusion of network interruptions, verified clock identity, complete log coverage or exact Windows checkout revision established. Terminal/EA lifecycle and checkpoint recovery remain investigation priorities; V8.3 proposed. Actual operational event counts and durations withheld. GAP-006/GAP-008/GAP-011/BUG-008 remain open; release INCONCLUSIVE.

- Extend correlation schema to 2 with conservative terminal startup and native summary/script load proximity, twelve additional tests, CI #82 146/146 PASS. Windows validation pending (#11 #13 #15).

- Evidence Agent V8.4 (#15): correlation schema 3 adds fixed lifecycle reason counters, preserving V8.3 outcomes and release uncertainty. CI and Windows verification pending.

V8.4 implementation 4fa38f4: push CI #84 run 49139939064 job 151162269688, exact revision 157 tests in 0.038s OK, actual job log inspected. Windows schema 3 regression and paired historical snapshot validation pending; no release acceptance or GAP closure.

V8.4 owner Windows transcript at e44df32 reports 157/157 tests in 0.051s OK. Two historical schema 3 reports reconcile all legacy schema 2 fields except version, and reason counters conserve outcomes. Observed startup outcomes include boundary-blocked and outside-window candidates; native summary has equal primary lifecycle boundary, not proof of removal or ordering. Actual operational counts and raw evidence withheld. Positive-path verification supported; snapshot hashes, boundary semantics, runtime identity and owner acceptance remain pending. V8.5 proposed: fixed-label boundary provenance and timestamp tie diagnostics without relaxing guards. GAP-006/GAP-008/GAP-011/BUG-008 remain open; release INCONCLUSIVE.

V8.5 (#15): boundary provenance and timestamp tie diagnostics specified at fc6b122, 14 synthetic tests at 6540f34, implementation at f718b91. Exact push CI #86 run 49140685997 job 151164665879: 171 tests in 0.073s OK, actual job log inspected. Correlation schema 4 preserves schema 3 reason/outcome semantics; fixed labels derived solely from existing Journal START/STOP/SHUTDOWN/SCRIPT/SCRIPT_OTHER grammar and existing sorted-clock guards. Latest applicable blocking boundary or precedence-selected equal boundary classified; same-clock distinct types mixed, independent tie-kind counters. No raw data, new platform semantics, inferred ordering or guard relaxation. Windows regression and paired historical validation pending. GAP-006/GAP-008/GAP-011/BUG-008 remain open; release INCONCLUSIVE.

V8.5 owner Windows transcript at 66e022f reports 171/171 tests in 0.056s OK and successful fast-forward. Two historical schema 4 reports preserve schema 3 legacy counters and reason counts; provenance and tie counters conserve their respective event populations. Selected blocking startup boundaries are terminal_other, and native summary equal primary boundary is script_other with primary-only tie, not recognized removal. These labels describe existing grammar coverage, not actual lifecycle semantics, distinct record counts or ordering. Raw evidence and operational counts withheld. Positive-path verification supported; snapshot hashes, runtime identity and owner acceptance pending. Proposed V8.6: private local review of selected unknown boundary messages followed by source-backed fixed lexical diagnostics, without changing guards. GAP-006/GAP-008/GAP-011/BUG-008 remain open; release INCONCLUSIVE.

V8.6 (#15): provisional fixed lexical hints for exclusively unknown selected lifecycle boundaries specified at e159bed, 13 synthetic tests at f207cbc, implementation at ad0d4d5. Correlation schema 5 preserves schema 4 guards, outcomes, reasons, provenance and ties; hints are not verified semantics. Raw selected messages unavailable to development agent; private local review and Windows verification pending. No MQL5/EX5/risk changes or GAP closure; release INCONCLUSIVE.

V8.6 verification: exact implementation ad0d4d5, push CI #88 run 49141512969 job 151167301102, 184 tests in 0.032s OK, actual job log inspected. Windows regression, historical paired-log hint validation and private semantic review pending. No release acceptance or guard relaxation.

V8.6 owner Windows transcript at 451cf73 reports 184/184 tests in 0.061s OK and fast-forward. Two historical schema 5 reports preserve prior outcomes, reasons, provenance and ties; unknown hint counts reconcile with exclusive unknown provenance. Selected terminal_other attributions are mixed_hints (distinct first-match categories among records at the selected clock), while selected script_other has removal lexical hint. Neither proves actual lifecycle semantics or distinct record count; no raw messages, private operational counts or identifiers published. Positive-path verification supported; private semantic review, snapshot hashes, runtime identity and owner acceptance pending. Proposed next: local selected-boundary review with sanitized evidence and source verification before changing grammar or guards; optional fixed-label mixed-hint composition diagnostics only if review warrants it. GAP-006/GAP-008/GAP-011/BUG-008 remain open; release INCONCLUSIVE.

V8.7 (#15): private selected-boundary locator review specified at 19702db, nine synthetic tests at 922c846, implementation at eb04589. Default correlation schema 5 unchanged. Explicit private-review wrapper fingerprints exact consumed bytes and identifies selected exclusively unknown Journal records with deduplicated locators and attribution counts, capped at 200 returned locators. No raw messages emitted. Source: MT5 platform logs help and Python 3.11 hashlib documentation; locator design original. CI verification and owner Windows review pending; no grammar or guard change, no GAP closure.

V8.7 CI verification: implementation eb04589, push CI #90 run 49465502747 job 152272817420, exact checked-out revision and actual job log: 193 tests in 0.046s OK. Default correlation schema 5 remains unchanged; opt-in private review schema 1 locators and fingerprints must remain local. Windows regression, CLI integration and manual semantic review remain pending. Digest identifies consumed bytes only, not authenticity or atomic capture. No grammar changes, guard relaxation, risk changes, release acceptance or GAP closure.

V8.7 owner-supplied Windows transcript reports 193 tests in 0.080s OK, successful private-review CLI on both historical pairs, schema 5 counters consistent with prior reported baseline, review schema 1 without truncation, and all input SHA-256 comparisons matching. Exact Windows HEAD absent from this transcript; revision binding pending. Private locator/message review and grammar validation pending; no private operational counts, hashes or raw records published. Hash comparison does not establish authenticity, completeness or atomic capture. No GAP closure or release acceptance.

V8.7 follow-up: owner reports exact Windows HEAD 767c43b552eaeb7ae2be07d1417b46963bdaea2256d95eb5d97ff6451c87813a and clean detached HEAD, consistent with expected tested revision. Private aggregate locator review is consistent with prior attribution counters; terminal hints include update and other, script hint removal. Actual message semantics remain unverified. No private counts, locators, hashes or raw messages published. Grammar validation and owner acceptance pending.

V8.8 (#15) implementation: spec fd085b3, synthetic correlation tests 53ec639, shared Journal classifier 188915b, correlation consumer b9d47cc, test schema alignment 6ada144, Journal parity tests 6092be5. Correlation schema 6 adds only terminal_environment and terminal_data_path provenance buckets and recognizes bounded removed (result code signed-32-bit) as script_removed; Journal schema 2 counters stay as before except recognized removal correctly increments native_script_remove_count. Default private review remains opt-in and excludes recognized shapes. The classifier treats all Terminal records as active conservative boundaries; reason/outcome, windows, tie precedence and release gate unchanged. No raw private records/paths/identifiers in public source or fixtures. Sources: MT5 official Platform Logs and Files/Folders help; Python re.fullmatch documentation; historical semantic samples reviewed privately by owner (shape-level only, not platform-wide grammar proof). CI #93 failed 18 legacy schema assertions immediately after first implementation; revised test expectations at 6ada144 and exact CI #94 passed 203 tests. Exact CI #95 at 6092be5, run 49830639408 job 153537363103: 207 tests in 0.147s OK; actual job log/checkout SHA inspected. Historical Windows replay, live parser acceptance, EX5/runtime identity and owner approval pending; GAP-006/GAP-008/GAP-011/BUG-008 open; release INCONCLUSIVE. Dashboard synchronization requires owner-assisted CLI.

V8.8 final shared-classifier alignment: Journal Terminal counting now calls the same terminal_type classifier as correlation (74a400a), preserving journal schema 2 counters and conservative unknown treatment. Exact push CI #96 run 49830877453 job 153538209481 checked out 74a400ab40d3f44639b964a8c0431ce3db94ee8861ada92329436b127de4593a; job log Ran 207 tests in 0.031s, OK. Prior #95 207 pass also inspected. Owner Windows same-day historical replay and private review required; no runtime/guard/risk acceptance or GAP closure.

V8.8 owner Windows verification: checkout expected documentation head a651b3eb6248b09d8178ed2d336c07c79692e9abcf84596a96b6a159a7d860ab after prior failed remote-tracking ref; exact HEAD confirmed, local Python regression 207 tests in 0.081s OK. Two same-day historical correlation schema-6 replays match prior outcome/reason/tie counts, while previously unknown selected Terminal boundary provenance is now mixed_types and previously unknown script boundary is script_removed, consistent with new shared grammar. All unknown-hint buckets clear in this sample. This is observed private owner transcript, not independent replay by agent. Private-review --private-review V8.8 replay, fresh snapshot integrity confirmation, loaded artifact identity, cross-broker MT5 evidence and owner acceptance still pending. Do not publish raw logs, user paths, device identifiers or operational counts. No guard changes; release INCONCLUSIVE, GAP-006/008/011 and BUG-008 remain open. Dashboard owner-assisted sync outstanding.

V8.8 owner private-review replay verification: on both previously paired same-day historical snapshots, Correlation Schema 6 reports no selected unknown boundary records, no locator truncation, and release gate INCONCLUSIVE. This matches expected reclassification and supplements exact-revision GitHub CI, Windows unit regression and historical correlation replay already recorded. This does not prove global message grammar coverage, runtime EX5 identity, snapshot completeness, live execution or release acceptance. No private paths, raw records, fingerprints or operating counts published. Follow-up priority: GAP-008 artifact identity and provenance evidence, while GAP-006/GAP-011/BUG-008 remain open; no risk/guard changes. Private Projects dashboard synchronization still requires owner-assisted local CLI.

GAP-008 phase-two disk continuity (#14): existing strict tools/verify-mql5-artifacts.ps1 extended with opt-in private BEFORE/AFTER receipts; no duplicate EX5 verifier. Fixed, private receipt schema binds full build revision, manifest/archive SHA256 and both installed EX5 SHA256 values. New read-only research/python/artifact_receipt.py rejects invalid or mismatched receipts and only returns DISK_CONTINUITY_MATCH / runtime_identity UNVERIFIED / release_gate INCONCLUSIVE. Synthetic Python tests (12 new) and PowerShell synthetic receipt tests (3 new checks) added; source references Microsoft Get-FileHash and MT5 Data Folder. Python exact-revision CI verified separately; Windows PowerShell regression and owner pre/post stable demo receipts pending. This is disk continuity only: no loaded process proof, no signed provenance, no EX5/runtime acceptance; do not close GAP-008, merge or release. Private dashboard sync remains owner-assisted.

GAP-008 implementation refinement: 4d3fc52 moves success banner after optional private receipt creation, avoiding false PASS presentation if private output fails. Full Python CI at earlier exact 5a5b53e (#100, 219 tests OK); no exact GitHub CI observed for this later PowerShell-only revision and Windows PowerShell test is not run yet. Verification remains pending and scope disk continuity only.

Evidence Manager V1 (#14) implemented as local Windows single-entry menu: research/python/evidence_manager.py and tools/FX-EA-Evidence.cmd. Reuses existing strict MQL5 verifier and private receipt comparator; defaults read-only, AFTER requires process-absent check and manual YES, never overwrites before/after, never starts MT5 or trades. Private config outside public repo, no secrets or raw paths published. Twelve synthetic Python tests added; exact run #102 at 700fc6f9fb24f36d951955d2318618349870b4fea475ad6fc3cddf28c484f6db job 158207914723 passed 231 tests in 0.053s OK, actual CI log inspected. Windows launcher/PowerShell integration and demo paired receipts remain owner-pending. No runtime identity, GAP closure, merge or release acceptance; gate INCONCLUSIVE. Project dashboard sync owner-assisted.

Evidence Manager V1 safety hardening: after successful verifier exit, wrapper explicitly reads and validates newly created private receipt before printing RECEIPT CREATED; prevents success reporting if receipt missing/malformed. Synthetic rejection case added. Exact commit a373099827563351a405315a061dd3e9fe37ab4c2ea90f3928e4ee291e86643b push CI #104 run 51220396227 job 158208720222 checked same SHA, Ran 232 tests in 0.158s OK, actual log inspected. Windows launcher, PowerShell synthetic tests, user private configuration and end-to-end demo session remain unverified; release INCONCLUSIVE, GAP-008 open. Never assume in-memory EX5 identity from disk continuity.

Evidence Manager V1 includes menu option 8 to launch the existing PowerShell synthetic artifact verifier tests with powershell.exe -NoProfile -NonInteractive -File and no multiline shell pasting. Synthetic test guards command argument vector and no shell use. Exact push CI #106 at 8bae48b6513a4de71e0332ddcacc0d025a06cb89b45232781a0da33e608c8c8a job 158209263903: 233 Python tests in 0.214s OK, checked exact revision and job log. This is Python CI only; Windows option 8 execution and other manager operations require owner test. GAP-008 open, release INCONCLUSIVE.
