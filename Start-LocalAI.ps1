$ErrorActionPreference = 'Stop'
$python = Join-Path $PSScriptRoot 'HistoryForge\.venv\Scripts\python.exe'
$config = Join-Path $PSScriptRoot '.runtime.json'
if (Test-Path -LiteralPath $config) { $python = (Get-Content -LiteralPath $config -Raw | ConvertFrom-Json).app_python }
if (-not $python -or -not (Test-Path -LiteralPath $python)) { throw 'Run Setup.cmd first.' }
& $python -B (Join-Path $PSScriptRoot 'HistoryForge\scripts\local_runtime.py') start
exit $LASTEXITCODE
