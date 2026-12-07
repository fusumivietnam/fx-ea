#requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Owner,
    [Parameter(Mandatory)][ValidateRange(1,2147483647)][int]$ProjectNumber,
    [Parameter(Mandatory)][string]$Repository,
    [string]$PlanPath,
    [switch]$Apply
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
function Read-GhJson {
    param([string[]]$Arguments)
    $raw = & gh @Arguments
    if ($LASTEXITCODE -ne 0) { throw 'GitHub CLI read failed.' }
    return (($raw -join [Environment]::NewLine) | ConvertFrom-Json)
}
function Get-Value($Item,[string]$Name) {
    $p = $Item.PSObject.Properties[$Name]
    if ($null -eq $p) { return '' }
    return [string]$p.Value
}
function Read-Items {
    $result = Read-GhJson @('project','item-list',"$ProjectNumber",'--owner',$Owner,'--limit','1000','--format','json')
    if ($result.totalCount -ne @($result.items).Count) { throw 'Incomplete project item list.' }
    return $result
}
function Find-Item($Snapshot,[int]$Number,[string]$Type) {
    $match = @($Snapshot.items | Where-Object {
        $null -ne $_.content -and (Get-Value $_.content 'repository') -ceq $Repository -and
        (Get-Value $_.content 'number') -eq "$Number" -and (Get-Value $_.content 'type') -ceq $Type
    })
    if ($match.Count -ne 1) { throw "Missing or ambiguous item #$Number ($Type)." }
    return $match[0]
}
$project = Read-GhJson @('project','view',"$ProjectNumber",'--owner',$Owner,'--format','json')
if ($project.public -ne $false -or $project.closed -ne $false -or $project.number -ne $ProjectNumber -or $project.owner.login -ine $Owner) { throw 'Expected the specified open private project.' }
$snapshot = Read-Items
if ($project.items.totalCount -ne $snapshot.totalCount) { throw 'Project changed while reading; retry.' }
if (-not $PlanPath) {
    if ($Apply) { throw 'Apply requires an explicit plan file.' }
    $snapshot.items | Where-Object { $null -ne $_.content -and (Get-Value $_.content 'repository') -ceq $Repository } | ForEach-Object {
        [pscustomobject]@{ Number = $_.content.number; Type = $_.content.type; Status = (Get-Value $_ 'status'); Priority = (Get-Value $_ 'priority'); Evidence = (Get-Value $_ 'evidence'); Approval = (Get-Value $_ 'approval') }
    } | Format-Table -AutoSize
    Write-Host 'READ ONLY - NO CHANGES WRITTEN'
    return
}
$fields = Read-GhJson @('project','field-list',"$ProjectNumber",'--owner',$Owner,'--limit','100','--format','json')
if ($fields.totalCount -ne @($fields.fields).Count) { throw 'Incomplete project field list.' }
$allowed = @{
    'Priority'='priority'; 'Target Version'='target Version'; 'Module'='module'; 'Work Type'='work Type'; 'Evidence'='evidence'; 'Status'='status'
}
# Normalize the top-level array across Windows PowerShell and PowerShell 7.
# Wrap in a JSON object so pipeline enumeration cannot change row shape.
$rawPlan = Get-Content -LiteralPath $PlanPath -Raw
if ([string]::IsNullOrWhiteSpace($rawPlan)) { throw 'Empty plan.' }
$envelope = ConvertFrom-Json -InputObject ('{"rows":' + $rawPlan + '}')
$plan = @($envelope.rows)
if ($null -eq $envelope.rows) { throw 'Empty plan.' }
if ($plan.Count -eq 0) { throw 'Empty plan.' }
$seen = @{}
$changes = @()
foreach ($row in $plan) {
    if ($row -isnot [pscustomobject]) { throw 'Plan row must be an object.' }
    if ($row.number -isnot [int] -and $row.number -isnot [long]) { throw 'Item number must be integer.' }
    if ($row.number -le 0 -or $row.number -gt 2147483647 -or $row.type -cnotin @('Issue','PullRequest')) { throw 'Invalid item identity.' }
    if (-not $allowed.ContainsKey([string]$row.field)) { throw 'Field not permitted (Approval is owner-only).' }
    if ($row.expected -isnot [string] -or $row.value -isnot [string] -or $row.reason -isnot [string] -or [string]::IsNullOrWhiteSpace($row.reason)) { throw 'Expected, value and reason strings required.' }
    $key = "$($row.type):$($row.number):$($row.field)"
    if ($seen.ContainsKey($key)) { throw 'Duplicate plan entry.' }
    $seen[$key] = $true
    if (($row.field -eq 'Status' -and $row.value -notin @('Todo','In Progress','Backlog','Ready','Testing','Review','Blocked')) -or ($row.field -eq 'Evidence' -and $row.value -notin @('Not Tested','Partial','Fail'))) { throw 'Acceptance transitions are owner-only.' }
    $item = Find-Item $snapshot $row.number $row.type
    if ((Get-Value $item 'status') -eq 'Done' -or (Get-Value $item 'approval') -in @('Approved','Rejected')) { throw "Protected item #$($row.number)." }
    $field = @($fields.fields | Where-Object { $_.name -ceq $row.field -and $_.type -eq 'ProjectV2SingleSelectField' })
    if ($field.Count -ne 1) { throw 'Missing or ambiguous select field.' }
    $option = @($field[0].options | Where-Object { $_.name -ceq $row.value })
    if ($option.Count -ne 1) { throw 'Missing or ambiguous option.' }
    $current = Get-Value $item $allowed[$row.field]
    if ($current -ceq $row.value) { continue }
    if ($current -cne $row.expected) { throw "Stale expected value for #$($row.number)." }
    $changes += [pscustomobject]@{ Number=$row.number; Type=$row.type; Field=$row.field; Key=$allowed[$row.field]; Expected=$current; Value=$row.value; ItemId=$item.id; FieldId=$field[0].id; OptionId=$option[0].id }
}
$changes | Select-Object Number,Type,Field,Expected,Value | Format-Table -AutoSize
Write-Host "PLANNED CHANGES: $($changes.Count)"
if (-not $Apply) { Write-Host 'DRY RUN - NO CHANGES WRITTEN'; return }
$completed = 0
foreach ($change in $changes) {
    $fresh = Find-Item (Read-Items) $change.Number $change.Type
    if ($fresh.id -cne $change.ItemId -or (Get-Value $fresh $change.Key) -cne $change.Expected -or (Get-Value $fresh 'status') -eq 'Done' -or (Get-Value $fresh 'approval') -in @('Approved','Rejected')) { throw "Concurrent change; stopped after $completed updates." }
    & gh project item-edit --id $change.ItemId --project-id $project.id --field-id $change.FieldId --single-select-option-id $change.OptionId | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Write failed after $completed updates; read back before retry." }
    $verified = Find-Item (Read-Items) $change.Number $change.Type
    if ((Get-Value $verified $change.Key) -cne $change.Value) { throw 'Readback mismatch; inspect project before retry.' }
    $completed++
}
Write-Host "SYNC COMPLETE: $completed/$($changes.Count)"
