[CmdletBinding()]
param([ValidateSet('Auto','Standard','High','Core')][string]$Profile='Auto')
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'setup\System.ps1')
$hardware = Get-ProjectSystem
$hardware.profile = Get-ProjectProfile $hardware $Profile.ToLowerInvariant()
$manifest = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'setup\dependencies.json') -Raw | ConvertFrom-Json
$report = @{hardware=$hardware; dependencies=$manifest.components; downloads_performed=$false}
$folder = Join-Path $PSScriptRoot '.setup'
New-Item -ItemType Directory -Path $folder -Force | Out-Null
$json = $report | ConvertTo-Json -Depth 8
[IO.File]::WriteAllText((Join-Path $folder 'system-report.json'), $json, (New-Object Text.UTF8Encoding($false)))
Write-Output $json
Write-Host 'Core = source/UI/video tools only; new voice/AI generation requires Standard or High.'
Write-Host 'Approved voices remain GPU-only. GPU eligibility is conservative; setup never installs display drivers.'
