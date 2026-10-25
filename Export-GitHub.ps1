[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$Destination)
$ErrorActionPreference = 'Stop'
$manifest = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'setup\dependencies.json') -Raw | ConvertFrom-Json
$python = Join-Path $PSScriptRoot 'HistoryForge\.venv\Scripts\python.exe'
if ($manifest.project -eq 'news') { $python = Join-Path $PSScriptRoot '.venv-chatterbox\Scripts\python.exe' }
if (Test-Path -LiteralPath (Join-Path $PSScriptRoot '.runtime.json')) {
    $python = (Get-Content -LiteralPath (Join-Path $PSScriptRoot '.runtime.json') -Raw | ConvertFrom-Json).base_python
}
if (-not (Test-Path -LiteralPath $python)) { throw 'Run Setup.cmd first, or call setup/export_github.py with an installed Python 3.12.' }
& $python -B (Join-Path $PSScriptRoot 'setup\export_github.py') --root $PSScriptRoot --destination $Destination --project $manifest.project
exit $LASTEXITCODE
