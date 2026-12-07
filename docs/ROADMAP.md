# Roadmap

Development status: V0.1 draft PR #10; approved main baseline remains V0.0. Status reconciled against owner-reported Windows build and GitHub CI on 2026-12-07.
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
| MetaEditor compile gate | Owner reports successful build wrapper completion at 94cc621, implying both targets passed zero errors/warnings and fresh EX5 checks; raw compiler summaries and build-evidence.json pending review |
| Native FxCoreTests | Pending runtime execution and journal evidence |
| Multi-symbol, stale quote, restart, lock and broker compatibility | Pending MT5 demo/tester evidence |
| V0.1 acceptance | Pending quality gate, review and owner approval |

Next: inspect build manifest, run native test script, then observation smoke tests (#13, #1, #11, #12). Keep execution disabled. Reference risk work may proceed offline; minimum central risk and reconciliation gates must be validated before any order-capable strategy activation, irrespective of version numbering. Full portfolio controls remain #5. See TECHNICAL_GAP_REGISTER.md and QUALITY_GATE.md. Roadmap tracks milestones; issues track tasks; changelog records changes. Update milestones whenever evidence changes, not by estimated percentages.
