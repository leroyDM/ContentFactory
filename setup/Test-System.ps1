$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'System.ps1')
$normal = @{windows=$true; architecture='x64'; build=22631; ram_gib=16; cores=12; gpus=@(@{name='test'; vram_mib=6144; driver='580.0'; compute='7.5'})}
if ((Get-ProjectProfile $normal) -ne 'standard') { throw 'Standard GPU detection failed' }
$high = $normal.Clone(); $high.ram_gib=32; $high.gpus=@(@{name='test';vram_mib=24576;driver='580.0';compute='8.9'})
if ((Get-ProjectProfile $high) -ne 'high') { throw 'High GPU detection failed' }
$low = $normal.Clone(); $low.ram_gib=8
if ((Get-ProjectProfile $low) -ne 'core') { throw 'Low-memory detection failed' }
$none = $normal.Clone(); $none.gpus=@()
if ((Get-ProjectProfile $none) -ne 'core') { throw 'Missing GPU detection failed' }
$new = $normal.Clone(); $new.gpus=@(@{name='untested';vram_mib=24576;driver='580.0';compute='12.0'})
if ((Get-ProjectProfile $new) -ne 'core') { throw 'Untested CUDA architecture was incorrectly accepted' }
$failed=$false
try { Get-ProjectProfile $low 'standard' | Out-Null } catch { $failed=$true }
if (-not $failed) { throw 'Explicit unsupported profile was not rejected' }
$arm=$normal.Clone(); $arm.architecture='ARM64'
$failed=$false
try { Get-ProjectProfile $arm | Out-Null } catch { $failed=$true }
if (-not $failed) { throw 'Unsupported architecture was not rejected' }
Write-Output '7 hardware selection checks passed; no installations or network calls.'
