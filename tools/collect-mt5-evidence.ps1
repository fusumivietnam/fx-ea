# Read-only MT5 evidence collection; no network or trading actions.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$TerminalDataDirectory,
    [Parameter(Mandatory=$true)][ValidatePattern('^\d{8}$')][string]$Date,
    [ValidateRange(1,7)][int]$Days = 1,
    [string]$PythonPath,
    [switch]$JournalOnly
)
$ErrorActionPreference = 'Stop'
$parserName = if ($JournalOnly) { 'journal_evidence.py' } else { 'mt5_evidence.py' }
$parser = Join-Path $PSScriptRoot ('..\research\python\' + $parserName)
if (-not (Test-Path -LiteralPath $parser -PathType Leaf)) { throw 'Evidence parser missing; restore reviewed checkout.' }
if ($PythonPath) {
    $exe = Get-Item -LiteralPath $PythonPath -ErrorAction Stop
    if ($exe.PSIsContainer -or $exe.Extension -ne '.exe') { throw 'PythonPath must identify an executable file.' }
    $python = $exe.FullName
} else {
    $command = Get-Command python -CommandType Application -ErrorAction Stop | Select-Object -First 1
    $python = $command.Source
}
if (-not $python -or -not (Test-Path -LiteralPath $python -PathType Leaf)) { throw 'Python executable not found.' }
$end = [datetime]::ParseExact($Date,'yyyyMMdd',[Globalization.CultureInfo]::InvariantCulture)
$logFolder = if ($JournalOnly) { 'Logs' } else { 'MQL5\Logs' }
$logs = Join-Path $TerminalDataDirectory $logFolder
$files = @()
$total = [long]0
for ($i = $Days-1; $i -ge 0; $i--) {
    $name = $end.AddDays(-$i).ToString('yyyyMMdd',[Globalization.CultureInfo]::InvariantCulture) + '.log'
    $item = Get-Item -LiteralPath (Join-Path $logs $name)
    if ($item.PSIsContainer -or $item.Length -le 0) { throw 'Requested log empty or invalid; flush the selected log and retry.' }
    $total += $item.Length
    if ($total -gt 32MB) { throw 'Snapshot size limit exceeded.' }
    $files += $item
}
$temp = Join-Path ([IO.Path]::GetTempPath()) ('fxea-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $temp | Out-Null
try {
    $snapshots = @()
    foreach ($item in $files) {
        $dest = Join-Path $temp $item.Name
        $before = Get-Item -LiteralPath $item.FullName
        if ($before.Length -ne $item.Length) { throw 'Log changed during selection; retry.' }
        Copy-Item -LiteralPath $item.FullName -Destination $dest
        $after = Get-Item -LiteralPath $item.FullName
        if ($after.Length -ne $before.Length -or $after.LastWriteTimeUtc -ne $before.LastWriteTimeUtc -or (Get-Item -LiteralPath $dest).Length -ne $before.Length) { throw 'Log changed during copy; retry.' }
        $snapshots += $dest
    }
    $arguments = @($parser)
    if ($Days -gt 1) { $arguments += '--consecutive' }
    $arguments += $snapshots
    & $python @arguments
    if ($LASTEXITCODE -ne 0) { throw 'Evidence parser rejected input.' }
}
finally {
    Remove-Item -LiteralPath $temp -Recurse -Force
}
