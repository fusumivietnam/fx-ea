# Instructions for contributors and AI
- Read README, project master, risk policy and relevant issue before editing.
- Check repository visibility before every publish; if public, only non-sensitive documentation and approved generic code. Never commit credentials, proprietary rules, private parameters, licensed books or account data. Treat issues and PRs as public too.
- Work on a scoped branch linked to an issue; avoid unrelated changes. Review existing files before editing; never force push.
- MQL5 execution and Python research stay separate; risk checks cannot be bypassed by strategies.
- Use closed bars, explicit timestamps and realistic costs; avoid lookahead and leakage.
- Provide reproducible tests, compiler logs and limitations. Never claim tests ran if they did not.
- Human approval required for live trading, risk changes and publication of proprietary material. Default to demo; do not enable live execution.
- Record assumptions, decisions, version and test evidence in the issue and changelog. No performance guarantees.

- Use the [MQL5 community register](knowledge/MQL5_COMMUNITY.md) for external research; check source permissions before copying code, preserve attribution and validate independently. Public does not mean licensed for redistribution.

- Mandatory quality workflow: read docs/CODING_STANDARD.md, docs/SOURCE_TRACEABILITY.md, docs/TECHNICAL_GAP_REGISTER.md and docs/QUALITY_GATE.md before implementing. Record source-derived facts separately from design decisions; never close a gap without observed evidence.

- Project-level instruction mirror: docs/PROJECT_INSTRUCTIONS.md. Keep it aligned with owner decisions and the technical policies; GitHub remains the authoritative work state.

- Reconcile the owner-designated GitHub Projects dashboard at session start/end via the approved local CLI workflow when direct access is unavailable. Report unsynchronized changes; never overwrite owner approvals or infer Done from merge. Keep private dashboard identifiers and exports out of public commits.

- Query CI by exact revision and all relevant event types (push, pull_request, workflow_dispatch, schedule as applicable); inspect actual job logs. Raw MT5 logs and private evidence must never enter public CI or commits. Aggregate reports remain private pending review.
