#requires -Version 5.1
$ErrorActionPreference='Stop'
$verify=Join-Path $PSScriptRoot '../tools/verify-mql5-artifacts.ps1'
$root=Join-Path ([IO.Path]::GetTempPath()) ('fxea-artifact-test-'+[guid]::NewGuid())
$e=Join-Path $root 'evidence'
$t=Join-Path $root 'terminal'
$rev='a'*64
function Hash($p) { (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash }
function Fixture {
    New-Item -ItemType Directory -Path $e,$t -Force | Out-Null
    Set-Content -LiteralPath (Join-Path $e 'source.zip') -Value 'synthetic archive'
    $rows=@()
    foreach ($target in @('Experts/ForexBots.mq5','Scripts/FxCoreTests.mq5')) {
        $bin=[IO.Path]::ChangeExtension($target,'.ex5')
        $stage=Join-Path (Join-Path $e 'stage/src/MQL5') $bin
        $installed=Join-Path (Join-Path $t 'MQL5') $bin
        New-Item -ItemType Directory -Path (Split-Path $stage),(Split-Path $installed) -Force | Out-Null
        Set-Content -LiteralPath $stage -Value "synthetic bytes $target"
        Copy-Item -LiteralPath $stage -Destination $installed -Force
        $log=Join-Path $e ((Split-Path $target -Leaf)+'.log')
        Set-Content -LiteralPath $log -Value '0 errors, 0 warnings'
        $rows+=@{target=$target;summary='0 errors, 0 warnings';ex5_sha256=(Hash $stage);log_sha256=(Hash $log)}
    }
    $m=@{revision=$rev;compiler_version='synthetic';compiler_sha256=('b'*64);source_archive_sha256=(Hash (Join-Path $e 'source.zip'));compile_results=$rows}
    return $m
}
$cases=@(
    @{name='matching';error='';mutate={param($m)}},
    @{name='wrong revision';error='Revision mismatch.';mutate={param($m) $m.revision='c'*64}},
    @{name='installed mismatch';error='Hash mismatch: Experts/ForexBots.mq5 installed';mutate={param($m) Add-Content -LiteralPath (Join-Path $t 'MQL5/Experts/ForexBots.ex5') -Value 'changed'}},
    @{name='staged mismatch';error='Hash mismatch: Experts/ForexBots.mq5 staged';mutate={param($m) Add-Content -LiteralPath (Join-Path $e 'stage/src/MQL5/Experts/ForexBots.ex5') -Value 'changed'}},
    @{name='missing installed';error='Missing file: Experts/ForexBots.mq5 installed';mutate={param($m) Remove-Item -LiteralPath (Join-Path $t 'MQL5/Experts/ForexBots.ex5')}},
    @{name='archive mismatch';error='Hash mismatch: source archive';mutate={param($m) Add-Content -LiteralPath (Join-Path $e 'source.zip') -Value 'changed'}},
    @{name='log mismatch';error='Hash mismatch: Experts/ForexBots.mq5 log';mutate={param($m) Add-Content -LiteralPath (Join-Path $e 'ForexBots.mq5.log') -Value 'changed'}},
    @{name='invalid summary';error='Invalid compiler summary: Experts/ForexBots.mq5';mutate={param($m) $m.compile_results[0].summary='1 error, 0 warnings'}},
    @{name='duplicate target';error='Missing or duplicate target: Experts/ForexBots.mq5';mutate={param($m) $m.compile_results[1]=$m.compile_results[0]}}
)
$passed=0
try {
    foreach ($case in $cases) {
        $m=Fixture
        & $case.mutate $m
        $m | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $e 'build-evidence.json') -Encoding UTF8
        $actual=''
        try { & $verify -EvidenceDirectory $e -TerminalDataDirectory $t -ExpectedCommit $rev }
        catch { $actual=$_.Exception.Message }
        if ($actual -cne $case.error) { throw "FAIL $($case.name): $actual" }
        Write-Host "PASS $($case.name)"
        $passed++
    }
    # New opt-in receipt path: confirm private capture, non-overwrite and fail-closed mismatch.
    $m=Fixture
    $m | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $e 'build-evidence.json') -Encoding UTF8
    $before=Join-Path $root 'before-private.json'
    $after=Join-Path $root 'after-private.json'
    & $verify -EvidenceDirectory $e -TerminalDataDirectory $t -ExpectedCommit $rev -ReceiptPhase BEFORE -PrivateReceiptPath $before
    & $verify -EvidenceDirectory $e -TerminalDataDirectory $t -ExpectedCommit $rev -ReceiptPhase AFTER -PrivateReceiptPath $after
    $b=Get-Content -LiteralPath $before -Raw | ConvertFrom-Json
    $a=Get-Content -LiteralPath $after -Raw | ConvertFrom-Json
    if ($b.phase -cne 'BEFORE' -or $a.phase -cne 'AFTER' -or
        $b.receipt_schema_version -ne 1 -or
        $b.build_manifest_sha256 -cne $a.build_manifest_sha256 -or
        @($b.targets).Count -ne 2 -or
        $b.targets[0].sha256 -cne $a.targets[0].sha256) { throw 'FAIL opt-in receipt contract' }
    Write-Host 'PASS private receipt capture'
    $passed++
    $failure=''
    try { & $verify -EvidenceDirectory $e -TerminalDataDirectory $t -ExpectedCommit $rev -ReceiptPhase BEFORE -PrivateReceiptPath $before }
    catch { $failure=$_.Exception.Message }
    if ($failure -cne 'Private receipt already exists.') { throw 'FAIL receipt overwrite guard' }
    Write-Host 'PASS receipt overwrite rejection'
    $passed++
    Add-Content -LiteralPath (Join-Path $t 'MQL5/Experts/ForexBots.ex5') -Value 'changed'
    $never=Join-Path $root 'must-not-write.json'
    $failure=''
    try { & $verify -EvidenceDirectory $e -TerminalDataDirectory $t -ExpectedCommit $rev -ReceiptPhase AFTER -PrivateReceiptPath $never }
    catch { $failure=$_.Exception.Message }
    if ($failure -notlike 'Hash mismatch:*' -or (Test-Path -LiteralPath $never)) {
        throw 'FAIL no receipt on verifier failure'
    }
    Write-Host 'PASS failed-verification receipt rejection'
    $passed++
    Write-Host "ARTIFACT TESTS PASS: $passed/$($cases.Count + 3)"
}
finally { if (Test-Path -LiteralPath $root) { Remove-Item -LiteralPath $root -Recurse -Force } }
