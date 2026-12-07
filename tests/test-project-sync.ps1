#requires -Version 5.1
[CmdletBinding()]
param([Parameter(Mandatory)][string]$Owner,[Parameter(Mandatory)][int]$ProjectNumber,[Parameter(Mandatory)][string]$Repository)
$ErrorActionPreference = 'Stop'
$sync = Join-Path $PSScriptRoot '../tools/sync-github-project.ps1'
$path = [IO.Path]::GetTempFileName()
$a = @{number=1;type='Issue';field='Priority';expected='P0';value='P1';reason='Regression only'}
$b = @{number=1;type='Issue';field='Evidence';expected='Partial';value='Partial';reason='Regression only'}
$cases = @(
    @{name='duplicate';rows=@($a,$a);error='Duplicate plan entry.'},
    @{name='distinct rows';rows=@($a,$b);error=''},
    @{name='single row';rows=@($b);error=''},
    @{name='empty';rows=@();error='Empty plan.'}
)
$passed=0
try {
    foreach ($case in $cases) {
        ConvertTo-Json -InputObject $case.rows -Depth 5 | Set-Content -LiteralPath $path -Encoding UTF8
        $actual=''
        try { & $sync -Owner $Owner -ProjectNumber $ProjectNumber -Repository $Repository -PlanPath $path }
        catch { $actual=$_.Exception.Message }
        if ($actual -cne $case.error) { throw "FAIL $($case.name): $actual" }
        Write-Host "PASS $($case.name)"
        $passed++
    }
    Write-Host "REGRESSION PASS: $passed/$($cases.Count)"
}
finally { Remove-Item -LiteralPath $path -ErrorAction SilentlyContinue }
