# Project dashboard sync protocol (#9)
The local owner-authenticated GitHub CLI is the only current write path. Keep private project identifiers, exports, plans and credentials outside the public repository.

Run tools/sync-github-project.ps1 with -Owner, -ProjectNumber and -Repository for a read-only summary. An optional -PlanPath points to an external JSON array of explicit changes. Default is dry run; -Apply requires an explicit plan. Example row (illustrative, not a current change): {"number":1,"type":"Issue","field":"Evidence","expected":"Not Tested","value":"Partial","reason":"Reviewed partial evidence in issue."}

Allowed fields: Priority, Target Version, Module, Work Type, Evidence, Status. Approval is never writable; Done, Approved and Rejected items are protected; the helper cannot set Done or Evidence Pass. Owner handles acceptance separately. Existing identical desired values are skipped. All rows are validated before writes. Each write checks the latest item state and reads back the result. Stop on error; prior writes may persist. No atomic compare-and-set or transaction across GitHub requests; use one operator and avoid concurrent edits. This helper does not add/delete items or configure workflows. CLI output field names are based on owner-observed schema; fail closed on missing mappings or invalid options.

## Acceptance tests (partially executed)
1. Read-only summary: expected 13 items at initial baseline.
2. No-op plan matching an existing value: zero planned changes, including with Apply.
3. Stale expected value for a genuinely different desired value: reject before any write.
4. Approval edit, Done transition, Evidence Pass, duplicate row, missing item/option: reject before any write.
5. On an owner-approved disposable test item, change a permitted field, verify readback, rerun and observe zero writes; restore original value with explicit plan.
6. Confirm automatic import of a real new scoped issue and default Todo; reopening does not imply acceptance and requires evidence review.
Owner Windows dry-run execution observed; exact PowerShell version and live write integration not yet verified. Initial 91-field synchronization was a separate owner-executed script.
Sources: https://cli.github.com/manual/gh_project_item-edit ; https://cli.github.com/manual/gh_project_item-list ; https://cli.github.com/manual/gh_project_field-list .

## Owner Windows evidence and multi-row defect
At ab0bcd0, read-only, no-op dry run, stale expected value, Approval and Done transition rejection, Evidence Pass rejection, invalid field, missing item and invalid option behaved as expected (9 checks). Duplicate row rejected for incorrect reason `Item number must be integer.` even with literal valid JSON; likely array enumeration difference. Normalize parsing with object envelope; regression pending. `tests/test-project-sync.ps1` is a dry-run integration fixture assuming issue #1 Priority P0, Evidence Partial, unprotected; check baseline first. No Apply in fixture. Sources: https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/convertfrom-json?view=powershell-5.1 and https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/convertfrom-json?view=powershell-7.4 .

Owner Windows regression at b745ec2: duplicate rejected with correct reason, distinct rows planned 1 change, single row planned 0, empty rejected; REGRESSION PASS 4/4; no writes. BUG-010 observed reproduction resolved; broader schema, Apply/readback and workflow trigger verification remain pending. Python CI #43 run 47877458617 completed success at that revision (not a PowerShell test).

Owner confirms Apply no-op result PLANNED CHANGES: 0 / SYNC COMPLETE: 0/0 after b745ec2 regression. Actual nonzero writes and auto-add integration pending. Use scoped GAP-008 issue for next legitimate dashboard integration test. Python CI #44 at ed0a1c7 completed success.

Owner Windows CLI transcript at b745ec2 confirms Issue #14 appeared with Todo, six explicit field changes previewed and applied, SYNC COMPLETE: 6/6 (per-write readback). Auto-add and default Todo observed for this issue. Post-write repeat and owner Approval initialization not yet evidenced; reopen/sub-issue/PR workflow triggers and concurrent failure paths untested. Python CI #46 at 96c6a77 success.

Owner confirmed post-write repeat 0/0 and screenshot shows Approval Pending on #14 and automation timeline added/moved to Todo. Normal reconciliation path accepted as observed; concurrent failures and other workflow triggers remain untested.
