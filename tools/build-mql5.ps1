param(
    [Parameter(Mandatory=$true)][string]$MetaEditor,
    [Parameter(Mandatory=$true)][string]$ExpectedCommit,
    [string]$EvidenceDirectory = ""
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$editor = (Resolve-Path -LiteralPath $MetaEditor).Path
if ([IO.Path]::GetExtension($editor) -ne '.exe') { throw 'Expected MetaEditor executable' }
if ($ExpectedCommit -notmatch '^(?:[0-9a-f]{40}|[0-9a-f]{64})$') { throw 'Full revision required' }
$head = (& git -C $root rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $head -ne $ExpectedCommit) { throw 'Revision mismatch' }
$dirty = & git -C $root status --porcelain --untracked-files=all
if ($LASTEXITCODE -ne 0 -or $dirty) { throw 'Clean checkout required' }
if (-not $EvidenceDirectory) {
    $EvidenceDirectory = Join-Path ([IO.Path]::GetTempPath()) ('fxea-evidence-' + [guid]::NewGuid())
}
if (Test-Path -LiteralPath $EvidenceDirectory) { throw 'Evidence directory must not exist' }
$evidence = (New-Item -ItemType Directory -Path $EvidenceDirectory).FullName
$stage = Join-Path $evidence 'stage'
New-Item -ItemType Directory -Path $stage | Out-Null
# Build only committed files, not ignored local overlays.
$archive = Join-Path $evidence 'source.zip'
& git -C $root archive --format=zip --output=$archive $head src/MQL5
if ($LASTEXITCODE -ne 0) { throw 'git archive failed' }
Expand-Archive -LiteralPath $archive -DestinationPath $stage
$mql = Join-Path $stage 'src/MQL5'
$targets = @('Experts/ForexBots.mq5','Scripts/FxCoreTests.mq5')
$results = @()
foreach ($target in $targets) {
    $source = Join-Path $mql $target
    $binary = [IO.Path]::ChangeExtension($source,'.ex5')
    $log = [IO.Path]::ChangeExtension($source,'.log')
    if ((Test-Path $binary) -or (Test-Path $log)) { throw 'Unexpected staged build output' }
    $args = @('/compile:"' + $source + '"', '/inc:"' + $mql + '"', '/log')
    # No terminal launch; compiler only. Require fresh output and explicit log result.
    $proc = Start-Process -FilePath $editor -ArgumentList $args -PassThru
    if (-not $proc.WaitForExit(180000)) { $proc.Kill(); throw 'Compiler timeout' }
    if (-not (Test-Path -LiteralPath $log)) { throw "Missing compiler log: $target" }
    $savedLog = Join-Path $evidence ((Split-Path $source -Leaf) + '.log')
    Copy-Item -LiteralPath $log -Destination $savedLog
    $lines = Get-Content -LiteralPath $savedLog
    $summary = @($lines | Where-Object { $_ -match '(?i)\b\d+\s+errors?,\s*\d+\s+warnings?\b' })
    if ($summary.Count -eq 0) { throw "Unrecognized compiler summary: $target" }
    # Strip filesystem provider metadata attached by Get-Content.
    $last = $summary[-1].ToString()
    if ($last -notmatch '(?i)\b0\s+errors?,\s*0\s+warnings?\b') { throw "Compiler quality gate failed: $target" }
    if (-not (Test-Path -LiteralPath $binary) -or (Get-Item $binary).Length -le 0) { throw "Missing fresh EX5: $target" }
    $results += [ordered]@{ target=$target; exit_code=$proc.ExitCode; summary=$last; log_sha256=(Get-FileHash $savedLog -Algorithm SHA256).Hash; ex5_sha256=(Get-FileHash $binary -Algorithm SHA256).Hash }
}
[ordered]@{ revision=$head; utc=(Get-Date).ToUniversalTime().ToString('o'); compiler_version=(Get-Item $editor).VersionInfo.FileVersion; compiler_sha256=(Get-FileHash $editor -Algorithm SHA256).Hash; source_archive_sha256=(Get-FileHash $archive -Algorithm SHA256).Hash; compile_results=$results; native_tests='not_run' } | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $evidence 'build-evidence.json') -Encoding UTF8
Write-Output "Compilation evidence: $evidence"
