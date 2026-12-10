# Roadmap

Development status: V0.1 draft PR #10; approved main baseline remains V0.0. Status reconciled against owner Windows build, runtime screenshots and CI on 2026-12-08.
| Version | Scope | Exit gate | Status / issue |
|---|---|---|---|
| 0.0 | Foundation | Docs and initial backlog | Baseline on main |
| 0.1 | Core engine | Compile, demo-only, multi-symbol smoke tests | In validation — #1 #2 #11 #12 #13 |
| 0.2 | Market structure and regime | Deterministic fixtures, no lookahead | Planned — #3 |
| 0.3 | Strategy interfaces | Private specifications approved, independent tests | Planned — #4 |
| 0.4 | Portfolio risk | Exposure, sizing and loss controls tested | Reference model in progress — #5 |
| 0.5 | Position management | Individual module ablation and stress tests | Planned — #6 |
| 0.6 | Monitoring | Restart, alerts and reconciliation tests | Planned — #7 |
| 0.9 | Candidate | Locked OOS, cost stress, demo evidence | Planned — #8 |
| 1.0 | Release | Explicit owner approval; rollback runbook | Not approved |

No dates or performance commitments. Proprietary implementation waits for private storage. Advanced ML is deferred until baseline evidence exists.

## V0.1 acceptance milestones
| Milestone | Evidence / status |
|---|---|
| Windows and Git setup | Owner reported operational |
| Python reference tests | 29/29, CI run [47852861661](https://github.com/fusumivietnam/fx-ea/actions/runs/47852861661) at 94cc621; Windows Python 3.14.6 also reported 29/29 on prior revision |
| MetaEditor compile gate | PASS at 27bcf34 — owner manifest output reviewed: both targets 0 errors/0 warnings; MetaEditor 6380; summary strings verified; installed EX5 hash verification 2/2 PASS; fresh runtime screenshot reviewed |
| Native FxCoreTests | 10/10 PASS in fresh owner screenshot after verified installation; post-run hashes and return code pending |
| Initial multi-symbol observation | Positive-path PASS: prior H1 and eight consecutive complete M1 aligned bars |
| Exclusive observation lock | Second-instance rejection and EA reinitialization observed; full terminal restart pending |
| Checkpoint creation | Same-bar M1 EA reinitialization: valid FXSYNC without duplicate FXOBS; next bars observed |
| Stale quote, restart and broker compatibility | Disconnect/reconnect supported by Experts and owner Journal confirmation; stale connected quote, clock skew, full process restart confirmation and broker compatibility pending |
| V0.1 acceptance | Pending quality gate, review and owner approval |

Next: cold-start history test, post-run artifact verification (#14), H1 regression and remaining negative-path tests (#13, #1, #11, #12). Keep execution disabled. Reference risk work may proceed offline; minimum central risk and reconciliation gates must be validated before any order-capable strategy activation, irrespective of version numbering. Full portfolio controls remain #5. See TECHNICAL_GAP_REGISTER.md and QUALITY_GATE.md. Roadmap tracks milestones; issues track tasks; changelog records changes. Update milestones whenever evidence changes, not by estimated percentages.

## V0.1 evidence tooling (#15, separate branch)
Offline Experts aggregate parser implemented; CI #60 and #61 47/47 PASS. Windows real log validation, artifact linkage, private evidence transport and review pending. No V0.1 gate closed.

Evidence tooling #15: V1 Windows unit tests and real log parsing supported by owner transcript; V2 56/56 CI PASS at 8013426. Dated collector implemented, pending Windows validation. Private transport and EX5 linkage remain open; no acceptance change.

Evidence tooling: Windows V2 56/56 tests and real snapshot analysis observed. Collector multi-Python discovery defect fixed in source; Windows retest pending (#15).

Collector Windows regression: explicit and default Python selection both succeeded at b10f21b; observed BUG-011 resolved. Cross-day real-log analysis and GAP-011 remain open (#15).

Owner Windows transcript at reviewed collector revision b10f21b reports successful two-day collection and schema V2 parsing. Scoped and unscoped alignment candidates were produced; no malformed events or truncated tails reported. Aggregate diagnostics include gaps, slow cycles and lock rejection; attribution to individual sessions and configurations remains pending. No raw logs or private operational counts published. Cross-day collection positive path supported, but continuity, complete session identity, artifact linkage and runtime acceptance remain unverified. GAP-011 and issue #15 remain open. No new unit tests executed.

V3 slow-event performance statistics implemented at 317e694, six synthetic tests at 56de00f. Push CI #65 run 48362514457 job 148512616809, exact revision CPython 3.11.18, 62 tests in 0.076s OK; actual job logs inspected. Statistics are conditional on emitted FXSLOW events, not the full timer distribution. Scoped/unscoped grouping is based on observed INIT, not verified identity. Windows V3 validation pending. Reuse existing #14 post-run verifier; no actual post-run hash check or loaded binary identity verified. No MQL5 or risk changes.

V3 real-log Windows positive-path supported at 2f5ee7e. Next: instrument bounded timer workload, compare baseline and telemetry-enabled demo tests, and complete post-run disk provenance. No timer interval or risk change approved.

V4 implementation: native test design at 41e31c3 (six new checks, not run), fixed-window accumulator ff2ae47, opt-in EA integration 26b27c0, Python tests dd75815 and parser 5727abd. Push CI #67 run 48366358929 job 148526281936, exact revision CPython 3.11.18, 67 tests in 0.101s OK; actual job log inspected. FXPERF windows count returned observation body invocations; measured total excludes aggregation/emission and queue delay. Mixed configurations, duplicate windows and missing log records cannot be independently ruled out. Native compile, 16-check script execution, telemetry OFF/ON parity, overhead, real FXPERF Windows parsing and post-run baseline artifact hashes pending. No risk/interval changes, no binary install, no release acceptance.

V4 Windows Python 67/67 PASS and strict two-target MQL5 build at f3d38b8 supported. Native validation, baseline post-run verification and installed V4 verification pending.

Baseline post-run disk SHA256 2/2 match supported by owner Windows transcript; original manifest not located, runtime identity remains unverified. Next: backup baseline, verify V4 staged/installed artifacts and native tests.

Owner Windows transcript confirms baseline EX5 backup outside repository and temporary directory, both backup hashes matching previously recorded baseline revision 27bcf34. V4 build evidence copied to persistent local storage, manifest present, both staged EX5 hashes match recorded f3d38b8 build values. Terminal process not found in supplied check. Installation and full V4 artifact verification pending; no runtime identity or release approval inferred. Local paths withheld.

Owner Windows verifier transcript confirms full pre-run V4 artifact verification 2/2 at build revision f3d38b8, after baseline backup and installation with terminal64 absent in process check. Source archive, saved compiler logs, manifest revision, staged and installed EX5 hashes passed existing verifier. Disk-only consistency; native runtime identity, script execution, OFF/ON parity, overhead and post-run V4 hashes pending. No release acceptance inferred.

Second Windows environment: owner transcript confirms checkout 336df13, Python 3.14.6 regression 67/67 in 0.080s, strict two-target MetaEditor 5.0.0.6380 build at 2026-12-10T03:29:39.7385436Z, both 0 errors/0 warnings and exit code 1, nonempty staged EX5. Binary hashes differ from previous environment; cause not established. Expected installed target paths absent in supplied hash attempt; terminal data root must be confirmed before installation. Previous machine evidence is not transferable runtime acceptance. New manifest native_tests=not_run; persistent storage, artifact verification and native tests pending. No private paths or identifiers published.

Owner transcript following environment migration confirms recovered f3d38b8 build manifest, both staged and installed EX5 hashes matching previously recorded values, and full artifact verifier reporting PASS 2/2, disk files only. Source checkout 336df13 is distinct from installed build revision f3d38b8. Separate 336df13 build evidence was not located in the searched temporary location; recovered original V4 artifacts used instead. Machine continuity and loaded runtime identity not independently established. Native 16 checks, telemetry OFF/ON parity, overhead, real FXPERF and post-run verification remain pending. No private paths, identifiers or runtime counts published.

Owner-supplied Experts transcript shows all 16 native FxCoreTests checks PASS and summary checks=16 failures=0, including six PerformanceMonitor accumulator checks, following recovered f3d38b8 installed disk verification. Script return code, explicit account-mode confirmation and independent loaded binary identity not supplied. Build manifest native_tests=not_run remains immutable; runtime evidence recorded separately. EA integration, full and partial FXPERF windows, OFF/ON parity, overhead and post-run hashes pending. No release acceptance.

Owner-supplied Experts excerpt after V4 native checks supports telemetry-enabled demo-style positive-path integration: multiple consecutive full 60-entry FXPERF windows, completed/early-exit conservation, phase sums within total, no reported overruns in these windows, and consecutive two-symbol FXOBS/FXSYNC candidates. Actual operational counts, durations, symbols and timestamps retained privately. Account mode and inputs not independently confirmed. Partial-window emission, isolated telemetry-OFF evidence, controlled tester parity, overhead, actual offline parser run on this log and post-run artifact verification remain pending. Low observed workload does not establish cause or resolution of earlier slow cycles. BUG-008/GAP-008/GAP-011 remain open.

Owner-supplied FXPERF excerpt supports final nonempty partial-window emission following full-window smoke evidence. Counter conservation, elapsed bounds and phase sums consistent; no reported overruns or early exits in supplied windows. Deinitialization trigger inferred from test sequence, not independently observed. Actual operational values retained privately. Isolated OFF segment, controlled parity and overhead, offline real-log parser execution and post-run artifact verification remain pending. BUG-008/GAP-008/GAP-011 remain open.

Owner-supplied schema V4 collector JSON from a real Experts snapshot confirms valid FXPERF aggregation, including full/partial windows, consistent entry/outcome and phase totals, no malformed events, truncated tails or reported overruns. Daily aggregate includes additional windows and mixed session scopes; exact window provenance and completeness are not established. Scoped and unscoped alignment candidates remain distinct; gap diagnostics require attribution. Offline parser positive-path integration supported, not independent raw-log inspection. OFF evidence, controlled parity/overhead, historical slow-cycle attribution and V4 post-run verification remain pending. BUG-008/GAP-008/GAP-011 remain open; release INCONCLUSIVE. No private operational values published.

V5 anonymous segment analytics and conservative synchronization latency implemented at 36fafa4; specification 0b506f0, ten synthetic tests d8498bb. Push CI #69 run 48533254931 job 149105848328, exact revision CPython 3.11.18, 77 tests in 0.319s OK; actual job logs inspected. Preserve V4 totals and add segment performance, observations, synchronization candidates, gaps, slow cycles and faults. Lock rejections remain global. Log clock latency is candidate-only, same snapshot, strict millisecond timestamps, nondecreasing matched observation/sync clocks; duplicates and ambiguous timestamps unavailable. Clock adjustment forward and missing records cannot be excluded; no cross-file latency inferred. Segment labels do not establish actual EA configuration or identity. Windows real-log validation pending. No MQL5, EX5, risk, execution or release changes.

Owner Windows transcript confirms V5 regression 77/77 in 0.057s and schema V5 real-log collector output. Common V4 aggregate fields match prior owner report; segment observation/sync/gap/performance sums reconcile, scoped/unscoped latency samples match alignment candidate counts, all supplied candidates measurable under V5 rules. Performance windows and gap events attributed to distinct observed segments. An unmatched scoped synchronization without observations requires checkpoint/reinitialization investigation; no causal conclusion. Segment configuration, true instance identity, complete raw-log provenance and exact Windows checkout revision not independently confirmed. All operational counts and latency values retained privately. OFF/ON controlled parity, overhead, historical slow-cycle attribution and post-run artifact hashes remain pending. BUG-008/GAP-008/GAP-011 remain open; release INCONCLUSIVE.

V6 gap intervals and exclusive alignment outcomes implemented at ed0cfaf; specification 5aa0330 and ten test cases f672fa3. Push CI #71 run 48598072202 job 149336202874, exact revision CPython 3.11.18, 87 tests in 0.090s OK; actual job log inspected. Preserve V5 fields except schema version 6. Gap minutes measure differences of printed broker bar stamps, not downtime or missing bars. Alignment outcome counts distinguish matched, repeated, zero/fewer/excess observations; legacy incomplete count unchanged. No inference of session calendar, configured timeframe, checkpoint or disconnect causality. Windows and real-log V6 acceptance pending. GAP-006/GAP-011/BUG-008 remain open, no MQL5/EX5/risk changes.

Owner Windows transcript confirms V6 regression 87/87 in 0.052s and schema V6 real-log collector output. Common V5 aggregate and segment fields match prior report. New gap statistics reconcile to accepted gap events and segment attribution; equal printed bar intervals occur in the same observed segment, not proof of shared downtime. Exclusive alignment outcomes reconcile globally, by scope and by segment, including a scoped no-observations event distinct from gap attribution. Legacy incomplete count intentionally includes unscoped matched events. No causal attribution, verified timeframe, exact Windows revision or raw-log completeness established. Actual operational counts and durations retained privately. V6 positive-path validation supported; post-run artifact verification, OFF/ON parity, overhead, historical slow-cycle attribution and recovery/replay remain pending. GAP-006/GAP-008/GAP-011/BUG-008 remain open; release INCONCLUSIVE.
