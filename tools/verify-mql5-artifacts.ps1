#requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$EvidenceDirectory,
    [Parameter(Mandatory)][string]$TerminalDataDirectory,
    [Parameter(Mandatory)][string]$ExpectedCommit,
    [ValidateSet('BEFORE','AFTER')][string]$ReceiptPhase = '',
    [string]$PrivateReceiptPath = ''
)
Set-StrictMode -Version Latest
if ([bool]$PrivateReceiptPath -ne [bool]$ReceiptPhase) { throw 'Receipt phase and private path must be supplied together.' }
$ErrorActionPreference = 'Stop'
function Assert-Hash([string]$Path,[object]$Expected,[string]$Label) {
    if ($Expected -isnot [string] -or $Expected -notmatch '^[0-9a-fA-F]{64}$') { throw "Invalid SHA256: $Label" }
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { throw "Missing file: $Label" }
    if ((Get-Item -LiteralPath $Path).Length -le 0) { throw "Empty file: $Label" }
    $actual = (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash
    if ($actual -ine $Expected) { throw "Hash mismatch: $Label" }
}
if ($ExpectedCommit -notmatch '^(?:[0-9a-f]{40}|[0-9a-f]{64})$') { throw 'Full expected revision required.' }
$evidence = (Resolve-Path -LiteralPath $EvidenceDirectory).Path
$terminal = (Resolve-Path -LiteralPath $TerminalDataDirectory).Path
$m = Get-Content -LiteralPath (Join-Path $evidence 'build-evidence.json') -Raw | ConvertFrom-Json
if ($m.revision -isnot [string] -or $m.revision -cne $ExpectedCommit) { throw 'Revision mismatch.' }
if ($m.compiler_version -isnot [string] -or [string]::IsNullOrWhiteSpace($m.compiler_version)) { throw 'Missing compiler version.' }
if ($m.compiler_sha256 -isnot [string] -or $m.compiler_sha256 -notmatch '^[0-9a-fA-F]{64}$') { throw 'Invalid compiler hash.' }
Assert-Hash (Join-Path $evidence 'source.zip') $m.source_archive_sha256 'source archive'
$targets = @('Experts/ForexBots.mq5','Scripts/FxCoreTests.mq5')
if (@($m.compile_results).Count -ne $targets.Count) { throw 'Unexpected compile result count.' }
$verified = @()
$receiptTargets = @()
foreach ($target in $targets) {
    $rows = @($m.compile_results | Where-Object { $_.target -ceq $target })
    if ($rows.Count -ne 1) { throw "Missing or duplicate target: $target" }
    $row = $rows[0]
    $pattern = '(?i)\b0\s+errors?,\s*0\s+warnings?\b'
    if ($row.summary -isnot [string] -or $row.summary -notmatch $pattern) { throw "Invalid compiler summary: $target" }
    $log = Join-Path $evidence ((Split-Path $target -Leaf) + '.log')
    Assert-Hash $log $row.log_sha256 "$target log"
    $summaries = @(Get-Content -LiteralPath $log | Where-Object { $_ -match '(?i)\b\d+\s+errors?,\s*\d+\s+warnings?\b' })
    if ($summaries.Count -eq 0 -or $summaries[-1].ToString() -cne $row.summary) { throw "Compiler log summary mismatch: $target" }
    $binary = [IO.Path]::ChangeExtension($target,'.ex5')
    $staged = Join-Path (Join-Path $evidence 'stage/src/MQL5') $binary
    $installed = Join-Path (Join-Path $terminal 'MQL5') $binary
    if ([IO.Path]::GetFullPath($staged) -ieq [IO.Path]::GetFullPath($installed)) { throw 'Staged and installed paths must be distinct.' }
    Assert-Hash $staged $row.ex5_sha256 "$target staged"
    Assert-Hash $installed $row.ex5_sha256 "$target installed"
    $verified += [pscustomobject]@{Target=$binary;SHA256=$row.ex5_sha256;Result='PASS'}
    $receiptTargets += [ordered]@{target=$binary.Replace([IO.Path]::DirectorySeparatorChar,'/');sha256=$row.ex5_sha256.ToLowerInvariant()}
}
Write-Host "REVISION: $ExpectedCommit"
$verified | Format-Table -AutoSize
Write-Host 'ARTIFACT VERIFICATION PASS: 2/2'
Write-Host 'DISK FILES ONLY - NATIVE RUNTIME NOT VERIFIED'

if ($PrivateReceiptPath) {
    # Opt-in only. Never write any evidence into the public repository checkout.
    $out = [IO.Path]::GetFullPath($PrivateReceiptPath)
    $parent = [IO.Path]::GetDirectoryName($out)
    if (-not (Test-Path -LiteralPath $parent -PathType Container)) { throw 'Private receipt directory does not exist.' }
    $repoRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..')).TrimEnd([IO.Path]::DirectorySeparatorChar,[IO.Path]::AltDirectorySeparatorChar)
    $prefix = $repoRoot + [IO.Path]::DirectorySeparatorChar
    if ($out.StartsWith($prefix,[StringComparison]::OrdinalIgnoreCase) -or
        $out.Equals($repoRoot,[StringComparison]::OrdinalIgnoreCase)) {
        throw 'Receipt path must be outside repository.'
    }
    if (Test-Path -LiteralPath $out) { throw 'Private receipt already exists.' }
    $receipt = [ordered]@{
        receipt_schema_version = 1
        phase = $ReceiptPhase
        revision = $ExpectedCommit.ToLowerInvariant()
        build_manifest_sha256 = (Get-FileHash -LiteralPath (Join-Path $evidence 'build-evidence.json') -Algorithm SHA256).Hash.ToLowerInvariant()
        source_archive_sha256 = $m.source_archive_sha256.ToLowerInvariant()
        targets = $receiptTargets
    }
    $json = $receipt | ConvertTo-Json -Depth 6
    $stream = [IO.File]::Open($out,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    try {
        $writer = [IO.StreamWriter]::new($stream,[Text.UTF8Encoding]::new($false))
        try { $writer.Write($json); $writer.Flush() }
        finally { $writer.Dispose() }
    } finally { $stream.Dispose() }
    Write-Host 'PRIVATE DISK RECEIPT WRITTEN - DO NOT PUBLISH'
}
