# Roadmap

Development status: V0.1 draft PR #10; approved main baseline remains V0.0. Status reconciled against owner Windows build, runtime screenshots and CI on 2026-12-08.
| Version | Scope | Exit gate | Status / issue |
|---|---|---|---|
| 0.0 | Foundation | Docs and initial backlog | Baseline on main |
| 0.1 | Core engine | Compile, demo-only, multi-symbol smoke tests | In validation — #1 #2 #11 #12 #13 |
| 0.2 | Market structure and regime | Deterministic fixtures, no lookahead | Offline reference in research — #3 |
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

## V0.2 research milestone (separate branch)
Confirmed pivots, same-kind classification and causal close-break events implemented; isolated Python 29/29 PASS with verified source/test blob identities. Full-suite CI 58/58 PASS at d2585b4 (run 47955335186); structural trend state, BOS/CHoCH labels, regime, MQL5 parity and owner acceptance pending. V0.1 remains independently under validation.
