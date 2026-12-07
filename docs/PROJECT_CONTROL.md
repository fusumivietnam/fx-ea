# Central project control
GitHub main is the approved public-safe baseline. Issues own work scope, PRs own changes, and evidence owns acceptance. Private configuration and research records remain in restricted storage. Never duplicate authoritative status in chat or spreadsheets.

## Decision rights
Owner approves risk, disclosure, live release and merge. Contributors propose changes; AI must report actual tool results, blockers and alternatives. Use one scoped branch per work package. No self-approved live release.

## Control cycle
Read AGENTS and linked issue → check visibility → define acceptance → implement → verify → open PR → owner review → merge → update changelog/status. Keep status: planned / in progress / review / blocked / accepted. A draft PR is not an accepted version. Record decision IDs, rationale, alternatives, owner and evidence links.

## Reporting
At each work session, reconcile open issues/PRs, report changes with links, pending evidence, next priority and practical recommendations. Weekly review recommended: overdue blockers, risk deviations, reproducibility and scope. Do not claim continuous monitoring without a configured schedule.

## Current decision register
- D-001: MT5/MQL5 execution, Python offline research; MT4 legacy reference.
- D-002: Public-safe content only; restricted strategy implementation stays outside public repository (#9).
- D-003: V0.1 first increment is observation-only; no order submission until risk and reconciliation contracts are validated.
- D-004: Default closed-bar H1 observation; broker symbols supplied explicitly, no account-specific presets published.

- D-005 (2026-12-06): Owner elects to keep GitHub Public and leverage MQL5 Community. Public-safe generic research and original code may proceed; third-party reuse requires verified permission, attribution and review. Restricted material stays private. See [community register](../knowledge/MQL5_COMMUNITY.md).

- D-006 (2026-12-07, proposed engineering decision): use isolated official MetaEditor build environment; do not expose a persistent runner with trading access to public PRs. Build and runtime acceptance are distinct. See MQL5_BUILD_PROTOCOL.md (#13).

## Roadmap reconciliation
After each milestone or material blocker change, reconcile ROADMAP.md with observed evidence, linked issues, GAP register and changelog. Distinguish owner-reported evidence, inspected artifacts and independently executed tests; do not promote a draft or close a release gate without acceptance. Keep main as approved baseline and draft roadmap on active PR until owner approves merge.

## Project dashboard reconciliation (#9)
Use the owner-designated private GitHub Projects dashboard for operational planning; Issues/PRs and evidence remain authoritative for acceptance. At session start reconcile the dashboard with open issues, PRs and CI. At session end propose only evidence-backed changed fields, preview before applying, verify by readback, and record pending synchronization if access is unavailable. Never reset owner approvals, auto-mark Done on merge, or expose private dashboard identifiers/exports in this public repository. Keep dashboard credentials local. Owner-provided CLI output confirms project dashboard initialization: 12 issues and one draft PR, 19 fields, 91 field writes completed and read back, 5 Todo/8 In Progress/0 Done, all approvals pending. Owner reports all seven views created; view filters and workflows not independently verified. Dashboard reconciliation is owner-assisted via authenticated local CLI; connector does not expose Projects V2. Do not publish private project IDs, URLs, exports or tokens in public repository.

Owner screenshots show auto-add (open issues/PRs), sub-issue import, and Todo actions on add/reopen; four enabled workflows indicated. Event execution and full disabled-workflow list not independently verified. Use the [project sync protocol](PROJECT_SYNC_PROTOCOL.md) and local helper for explicit field changes; owner acceptance remains manual.

Owner Windows CLI transcript at b745ec2 confirms Issue #14 appeared with Todo, six explicit field changes previewed and applied, SYNC COMPLETE: 6/6 (per-write readback). Auto-add and default Todo observed for this issue. Post-write repeat and owner Approval initialization not yet evidenced; reopen/sub-issue/PR workflow triggers and concurrent failure paths untested. Python CI #46 at 96c6a77 success.
