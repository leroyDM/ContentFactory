$ErrorActionPreference = 'Stop'
$python = Join-Path $PSScriptRoot 'HistoryForge\.venv\Scripts\python.exe'
$config = Join-Path $PSScriptRoot '.runtime.json'
if (Test-Path -LiteralPath $config) {
    $python = (Get-Content -LiteralPath $config -Raw | ConvertFrom-Json).app_python
}
if (-not $python -or -not (Test-Path -LiteralPath $python)) { throw 'Run Setup.cmd first.' }
Push-Location (Join-Path $PSScriptRoot 'HistoryForge')
try {
    if ($args.Count) { & $python -B -m historyforge @args }
    else { & $python -B -m historyforge --help }
    exit $LASTEXITCODE
} finally { Pop-Location }
